"""Run one installed ShadowBot app by an official file trigger (Windows)."""
import argparse
import json
import msvcrt
import os
from pathlib import Path
import socket
import subprocess
import time
from uuid import UUID, uuid4

ACTIVE = {"queued", "queueing", "waiting", "pending", "running", "executing",
          "starting", "stopping", "in_progress"}
RUNNING = {"running", "executing", "starting", "in_progress"}
CODES = {"app_resolved": 0, "started": 0, "completed": 0, "robot_busy": 2, "launcher_busy": 2,
         "start_unconfirmed": 3, "accepted_not_started": 3, "no_request_record": 3, "task_not_successful": 4}


def cli_failure(args, result, reply):
    """Report the operation and a bounded reason, never arguments or raw CLI output."""
    operation = " ".join(args).split(" --", 1)[0]
    error = reply.get("error") or reply
    code = error.get("code") if isinstance(error, dict) else error
    reasons = {
        "not_supported": "当前模式不支持该操作",
        "not_logged_in": "账号未登录",
        "unauthorized": "未获授权",
        "permission_denied": "权限不足",
        "robot_busy": "运行机忙",
        "not_found": "未找到目标",
        "timeout": "请求超时",
    }
    key = str(code).lower()
    if key in reasons:
        reason = f"{key} ({reasons[key]})"
    elif isinstance(code, int):
        reason = f"错误码 {code}"
    elif not reply:
        reason = "未返回有效 JSON"
    else:
        reason = "命令被拒绝" if result.returncode else "未确认成功"
    return RuntimeError(f"ShadowBot CLI {operation}: {reason}，退出码 {result.returncode}")


class Launcher:
    def __init__(self, args):
        self.app = str(args.app_id) if args.app_id else None
        self.app_name = args.app_name.strip()
        self.name = "rpa-file-" + args.request_id.hex
        self.root = Path(os.environ["LOCALAPPDATA"]) / "ShadowBot" / "rpa-file-launch"
        self.folder = self.root / args.request_id.hex
        self.marker = self.folder / "request.trigger"
        self.receipt = self.root / (str(args.request_id) + ".json")
        self.cli = args.cli
        self.check_only = getattr(args, "check_only", False)
        self.seconds = args.confirm_seconds
        self.owned = self.armed = False

    def call(self, *args):
        flags = [] if args[:4] == ("console", "trigger", "file", "add") else ["--timeout", "5s"]
        try:
            result = subprocess.run([self.cli, *flags, *args],
                                    capture_output=True, encoding="utf-8", timeout=8)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"ShadowBot CLI {' '.join(args[:3])} 超时") from None
        try:
            reply = json.loads(result.stdout.strip() or (result.stderr if result.returncode else "") or "{}")
        except json.JSONDecodeError:
            reply = {}
        if not isinstance(reply, dict):
            reply = {}
        if result.returncode or reply.get("ok") is not True:
            raise cli_failure(args, result, reply)
        return reply.get("data")

    def history(self):
        return self.call("console", "task", "history", "--page-size", "100")["items"]

    def busy(self):
        active = any(row["statusName"] in ACTIVE for row in self.history())
        state = self.call("system", "state")
        if state.get("currentMode") != "console" or type(state.get("hasRunningTask")) is not bool:
            raise RuntimeError("Robot state unavailable")
        return active or state["hasRunningTask"] or state.get("isStudioBusy") or state.get("runningTask")

    def triggers(self):
        return [item for item in self.call("console", "trigger", "file", "list")["items"]
                if item.get("name") == self.name and item.get("appId") == self.app]

    def save(self, task=None):
        tmp = self.receipt.with_suffix(".new")
        with tmp.open("w", encoding="utf-8") as fp:
            json.dump({"appId": self.app, "taskId": task}, fp)
            fp.flush()
            os.fsync(fp.fileno())
        tmp.replace(self.receipt)

    def match(self):
        tasks = [t for t in self.history() if t.get("sourceName") == self.name
                 and t.get("appId") == self.app]
        if len(tasks) > 1:
            raise RuntimeError("Several tasks matched this request")
        return tasks[0] if tasks else None

    @staticmethod
    def task_result(task):
        status = task["statusName"]
        if status == "completed":
            outcome = "completed"
        elif status in RUNNING:
            outcome = "started"
        elif status in ACTIVE:
            outcome = "accepted_not_started"
        else:
            outcome = "task_not_successful"
        return dict(result=outcome, taskId=task["taskId"], taskStatus=status)

    def lookup(self):
        """Read the original receipt and its task without creating or cleaning anything."""
        if not self.receipt.exists():
            return dict(result="no_request_record")
        old = json.loads(self.receipt.read_text(encoding="utf-8"))
        app_id = str(UUID(old["appId"]))
        if self.app and self.app != app_id:
            return dict(result="request_for_different_app")
        self.app = app_id
        task_id = old["taskId"]
        if task_id:
            task = self.call("console", "task", "status", "--task-id", task_id)
            if task.get("taskId") != task_id or task.get("appId", app_id) != app_id:
                return dict(result="start_unconfirmed")
        else:
            task = self.match()
        if not task:
            return dict(result="start_unconfirmed")
        if self.check_only and not task.get("appName"):
            # Only resolve the application if the task cannot verify its name.
            resolved = resolve_app(self, self.app_name)
            if resolved["result"] != "app_resolved":
                return resolved
            if self.app != app_id:
                return dict(result="request_for_different_app")
        elif task.get("appName") and task["appName"] != self.app_name:
            return dict(result="request_for_different_app")
        return self.task_result(task)

    def start(self):
        if self.receipt.exists():
            self.armed = True
            answer = self.lookup()
            self.owned = answer["result"] != "request_for_different_app"
            return answer
        if self.busy():
            return dict(result="robot_busy")

        self.folder.mkdir()  # Inherit the interactive account ACL (no private TEMP-dir ACL).
        self.owned = True
        details = json.dumps(dict(folderPath=str(self.folder), filesToMonitor=self.marker.name,
                                  includeSubFolders=False, fileEventsToMonitor=1), ensure_ascii=False)
        self.call("console", "trigger", "file", "add", "--app-id", self.app,
                  "--name", self.name, "--details-json", details,
                  "--enabled=false", "--queue-when-busy=false")
        records = self.triggers()
        if len(records) != 1:
            raise RuntimeError("New file trigger was not uniquely identified")
        self.call("console", "trigger", "enable", "--id", records[0]["id"])
        time.sleep(0.8)
        if self.busy():
            return dict(result="robot_busy")

        self.save()  # Durable receipt BEFORE touching the trigger file.
        self.armed = True
        self.marker.touch(exist_ok=False)
        end = time.monotonic() + self.seconds
        lookup_error = None
        while time.monotonic() < end:
            try:
                task = self.match()
                if task:
                    self.save(task["taskId"])
                    return self.task_result(task)
            except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError) as exc:
                lookup_error = str(exc)
            time.sleep(0.6)
        return dict(result="start_unconfirmed", lookupError=lookup_error)

    def clean(self):
        errors = []
        for action in (lambda: self.marker.unlink(missing_ok=True), self.delete_trigger,
                       lambda: self.folder.rmdir() if self.folder.exists() else None):
            try:
                action()
            except Exception as exc:
                errors.append(str(exc))
        return errors

    def delete_trigger(self):
        for trigger in self.triggers():
            self.call("console", "trigger", "delete", "--id", trigger["id"])

    def run(self):
        if self.check_only:
            try:
                return self.lookup()
            except (OSError, ValueError, RuntimeError, KeyError, TypeError, AttributeError) as exc:
                return dict(result="start_unconfirmed", detail=str(exc))
        errors = []
        try:
            self.root.mkdir(exist_ok=True, parents=True)
            with (self.root / "launcher.lock").open("a+b") as lock:
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                except OSError as exc:
                    if exc.errno == 13:
                        return dict(result="launcher_busy")
                    raise
                try:
                    answer = self.start()
                except Exception as exc:
                    answer = dict(result="start_unconfirmed" if self.armed else "preflight_failed",
                                  detail=str(exc))
                finally:
                    if self.owned:
                        errors = self.clean()
        except Exception as exc:
            answer = dict(result="start_unconfirmed" if self.armed else "preflight_failed",
                          detail=str(exc))
        if errors:
            answer["cleanupErrors"] = errors
        return answer


def resolve_app(launcher, name):
    found = set()
    for kind in ("developed", "subscribed"):
        for page in range(1, 101):
            result = launcher.call("console", "app", "--app-type", kind, "--search", name,
                                   "--page", str(page), "--page-size", "50")
            items, size = result["items"], result["pageSize"]
            if result.get("page") != page or type(size) is not int or size < 1 or not isinstance(items, list):
                raise RuntimeError("App listing is incomplete")
            for item in items:
                if item.get("appName") == name:
                    found.add(UUID(item["appId"]))
            if len(items) < size:
                break
        else:
            raise RuntimeError("App listing is incomplete")
    if len(found) != 1:
        return dict(result="app_not_found" if not found else "ambiguous_app")
    launcher.app = str(found.pop())
    return dict(result="app_resolved")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app_name", help="Exact app name in the local ShadowBot console")
    parser.add_argument("--request-id", type=UUID, help="Reuse this ID when checking the same request")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-only", action="store_true", help="Read the original request without writing or triggering")
    mode.add_argument("--resolve-only", action="store_true", help="Verify app name without running")
    parser.add_argument("--confirm-seconds", type=int, choices=range(5, 61), default=15,
                        metavar="5..60")
    default_cli = str(Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
                      / "ShadowBot" / "shadowbot.shell-cli.exe")
    parser.add_argument("--cli", default=os.environ.get("SHADOWBOT_OFFICIAL_CLI", default_cli))
    args = parser.parse_args()
    if args.check_only and not args.request_id:
        parser.error("--check-only requires the original --request-id")
    args.request_id = args.request_id or uuid4()
    args.app_id = None
    launcher = Launcher(args)
    try:
        if args.check_only:
            result = launcher.run()
        else:
            result = resolve_app(launcher, launcher.app_name)
            if result["result"] == "app_resolved" and not args.resolve_only:
                result = launcher.run()
    except Exception as exc:
        result = dict(result="preflight_failed", detail=str(exc))
    print(json.dumps(dict(computer=socket.gethostname(), appName=args.app_name,
                          appId=launcher.app, requestId=str(args.request_id), **result),
                     ensure_ascii=True))
    return 5 if result.get("cleanupErrors") else CODES.get(result["result"], 1)


if __name__ == "__main__":
    raise SystemExit(main())
