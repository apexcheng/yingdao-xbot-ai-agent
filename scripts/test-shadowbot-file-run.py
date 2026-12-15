"""Local regression checks. No ShadowBot app or official CLI is started."""
import importlib.util
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import uuid4

path = Path(__file__).with_name("shadowbot-file-run.py")
spec = importlib.util.spec_from_file_location("launcher", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class LauncherTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, LOCALAPPDATA=temp.name)
        env.start()
        self.addCleanup(env.stop)
        self.args = SimpleNamespace(app_id=uuid4(), request_id=uuid4(), cli="dummy", confirm_seconds=5)

    def test_busy_creates_no_trigger_or_receipt(self):
        launcher = module.Launcher(self.args)
        with patch.object(launcher, "busy", return_value=True), patch.object(launcher, "call") as cli:
            self.assertEqual(launcher.run()["result"], "robot_busy")
            cli.assert_not_called()
        self.assertFalse(launcher.receipt.exists())
        self.assertFalse(launcher.folder.exists())

    def test_lookup_failure_after_marker_never_resubmits(self):
        args = self.args
        launcher = module.Launcher(args)
        order = []
        task = dict(taskId="task-1", statusName="completed")
        def call(*argv):
            order.append(argv)
            if argv[:4] == ("console", "trigger", "file", "list"):
                return {"items": [{"name": launcher.name, "id": "trigger-1", "appId": launcher.app}]}
            raise_if_marker_missing = argv[:3] == ("console", "task", "history")
            if raise_if_marker_missing:
                raise OSError("history temporarily unavailable")
            return None
        with patch.object(launcher, "call", side_effect=call), patch.object(launcher, "busy", return_value=False), \
             patch.object(module.time, "sleep"), patch.object(module.time, "monotonic", side_effect=[0, 0, 6]):
            self.assertEqual(launcher.run()["result"], "start_unconfirmed")
        self.assertTrue(launcher.receipt.exists())
        self.assertFalse(launcher.folder.exists())
        adds = [x for x in order if x[:4] == ("console", "trigger", "file", "add")]
        self.assertEqual(len(adds), 1)
        self.assertIn("--queue-when-busy=false", adds[0])
        replay = module.Launcher(args)
        with patch.object(replay, "history", return_value=[dict(task, appId=replay.app, sourceName=replay.name)]), \
             patch.object(replay, "triggers", return_value=[]), patch.object(replay, "call") as cli:
            self.assertEqual(replay.run()["taskId"], "task-1")
            cli.assert_not_called()

    def test_no_state_no_launch(self):
        launcher = module.Launcher(self.args)
        with patch.object(launcher, "busy", side_effect=RuntimeError("state not available")), \
             patch.object(launcher, "call") as cli:
            self.assertEqual(launcher.run()["result"], "preflight_failed")
            cli.assert_not_called()
        self.assertFalse(launcher.receipt.exists())

    def test_busy_after_registration_no_marker_and_trigger_deleted(self):
        launcher = module.Launcher(self.args)
        order = []
        def call(*argv):
            if argv[-2:] == ("--id", "trigger-1"):
                order.append(argv[2])
            return None
        with patch.object(launcher, "busy", side_effect=[False, True]), \
             patch.object(launcher, "triggers", return_value=[{"id":"trigger-1"}]), \
             patch.object(launcher, "call", side_effect=call), patch.object(module.time, "sleep"):
            self.assertEqual(launcher.run()["result"], "robot_busy")
        self.assertEqual(order, ["enable", "delete"])
        self.assertFalse(launcher.receipt.exists())
        self.assertFalse(launcher.folder.exists())


    def test_exact_match_and_duplicate_refused(self):
        one, other = str(self.args.app_id), str(uuid4())
        launcher = module.Launcher(self.args)
        def listing(name, uid):
            return {"items":[{"appName":name, "appId":uid}], "pageSize":50, "page":1}
        with patch.object(launcher, "call", side_effect=[listing("similar app", other), listing("app", one)]):
            self.assertEqual(module.resolve_app(launcher, "app")["result"], "app_resolved")
            self.assertEqual(launcher.app, one)
        with patch.object(launcher, "call", side_effect=[listing("app", other), listing("app", one)]):
            self.assertEqual(module.resolve_app(launcher, "app")["result"], "ambiguous_app")

    def test_check_only_missing_never_starts(self):
        self.args.check_only = True
        launcher = module.Launcher(self.args)
        with patch.object(launcher, "call") as cli:
            self.assertEqual(launcher.run()["result"], "no_request_record")
            cli.assert_not_called()
        self.assertFalse(launcher.receipt.exists())


if __name__ == "__main__":
    unittest.main()
