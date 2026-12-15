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


class Launcher:
    def __init__(self, args):
        self.app = str(args.app_id) if args.app_id else None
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
        result = subprocess.run([self.cli, *flags, *args],
                                capture_output=True, encoding="utf-8", timeout=8)
        if result.returncode:
            raise RuntimeError(f"ShadowBot CLI rejected {' '.join(args[:4])}")
        reply = json.loads(result.stdout)
        if reply.get("ok") is not True:
            raise RuntimeError(f"ShadowBot CLI did not confirm {' '.join(args[:4])}")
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
        if tasks:
            self.save(tasks[0]["taskId"])
            return tasks[0]
        return None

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

    def start(self):
        if self.check_only and not self.receipt.exists():
            return dict(result="no_request_record")
        if self.receipt.exists():
            self.armed = True
            old = json.loads(self.receipt.read_text(encoding="utf-8"))
            if old["appId"] != self.app:
                return dict(result="request_for_different_app")
            self.owned = True
            if old["taskId"]:
                task = self.call("console", "task", "status", "--task-id", old["taskId"])
            else:
                task = self.match()
            return self.task_result(task) if task else dict(result="start_unconfirmed")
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
    mode.add_argument("--check-only", action="store_true", help="Never trigger; check an existing request")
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
        result = resolve_app(launcher, args.app_name.strip())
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
