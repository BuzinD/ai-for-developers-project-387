import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import calendar_audit as calendar
from scripts import publish_audit as publisher


class GitHub:
    """In-memory responses at the gh CLI boundary. No network or credentials."""

    def __init__(self):
        self.issues = []
        self.comments = []
        self.labels = []
        self.fixed = False

    def __call__(self, *args, body=None):
        if args[0] == "api":
            path = args[-1].split("?")[0]
            values = {"issues": self.issues, "comments": self.comments, "labels": self.labels}
            items = values[path.split("/")[-1]]
            return json.dumps([items[:1], items[1:]])
        if args[:2] == ("issue", "create"):
            number = len(self.issues) + 1
            url = f"https://github.com/test/demo/issues/{number}"
            labels = args[args.index("--label") + 1].split(",") if "--label" in args else []
            self.issues.append({"number": number, "state": "open", "html_url": url,
                                "user": {"login": publisher.BOT}, "body": body, "labels": labels,
                                "title": args[args.index("--title") + 1]})
            return url
        if args[:2] == ("label", "create"):
            self.labels.append({"name": args[2]})
            return ""
        if args[:2] == ("issue", "comment"):
            self.comments.append({"user": {"login": publisher.BOT}, "body": body})
            return ""
        if args[:2] == ("issue", "view"):
            refs = [{"number": 42, "url": "https://github.com/test/demo/pull/42"}] if self.fixed else []
            return json.dumps({"closedByPullRequestsReferences": refs})
        if args[:2] == ("pr", "view"):
            return json.dumps({"url": "https://github.com/test/demo/pull/42", "mergedAt": "2026-01-01T10:00:00Z"})
        raise AssertionError(args)


@patch.dict(os.environ, GITHUB_REPOSITORY="test/demo", RUN_URL="https://example.org/run",
            ARTIFACT_URL="https://example.org/report")
class CalendarAudit(unittest.TestCase):
    def setUp(self):
        self.github = GitHub()
        self.report = {"mode": "live", "app": "https://calendar.example.org", "endpoint": calendar.ENDPOINT,
                       "observed_at": "2026-12-24T11:00:00Z", **calendar.inspect_calendar(calendar.training_calendar())}

    def publish(self, **changes):
        report = self.report | changes
        with patch.object(publisher, "gh", self.github):
            return publisher.publish(report, {"status": report["status"], "summary": "Вывод.", "action": "Проверить."})

    def test_training_is_isolated_and_repeat_does_not_post(self):
        self.publish(mode="training")
        os.environ["RUN_URL"] = "https://example.org/rerun"
        self.publish(mode="training")
        self.assertEqual(len(self.github.issues), 2)  # log plus a single finding
        self.assertEqual(len(self.github.comments), 1)
        task = self.github.issues[1]
        self.assertIn("needs-triage", task["labels"])
        self.assertIn("training", task["labels"])
        self.assertIn("Учебн", task["title"])
        self.assertIn("https://example.org/run", task["body"])
        self.assertIn("https://example.org/report", task["body"])
        self.publish()
        self.assertEqual(len(self.github.issues), 3)
        self.assertIn("bug", self.github.issues[-1]["labels"])

    def test_clear_only_logs_and_partial_calendar_cannot_confirm_a_fix(self):
        payload = calendar.training_calendar()
        payload["days"][1]["slots"] = []
        self.publish(**calendar.inspect_calendar(payload))
        self.assertEqual(len(self.github.issues), 1)
        with tempfile.TemporaryDirectory() as temp, patch.object(calendar, "urlopen") as request:
            request.side_effect = TimeoutError()
            calendar.collect(Path(temp), self.report["app"], False)
            report = json.loads((Path(temp) / "observations.json").read_text())
            self.assertEqual(report["status"], "no_data")
            self.publish(**report)
            self.publish(**report)
        self.assertEqual(len(self.github.comments), 2)
        self.assertIn("Исправление не подтверждено", self.github.comments[-1]["body"])
        payload["days"].pop()
        with self.assertRaises(ValueError):
            calendar.inspect_calendar(payload)

    def test_recurrence_requires_merged_fix_and_links_both_sources(self):
        self.publish()
        self.github.issues[1].update(state="closed", state_reason="completed")
        self.publish()
        self.assertEqual(len(self.github.issues), 2)
        self.github.fixed = True
        self.publish(status="no_data", error="TimeoutError", http_status=None)
        self.assertEqual(len(self.github.issues), 2)
        self.publish()
        self.publish()
        self.assertEqual(len(self.github.issues), 3)
        self.assertIn("/issues/2", self.github.issues[-1]["body"])
        self.assertIn("/pull/42", self.github.issues[-1]["body"])

    def test_disagreeing_model_cannot_open_an_issue(self):
        with patch.object(publisher, "gh", self.github), self.assertRaises(ValueError):
            publisher.publish(self.report, {"status": "clear"})
        self.assertFalse(self.github.issues)
