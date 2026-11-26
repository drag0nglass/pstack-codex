#!/usr/bin/env python3
"""Exercise packaged commands against disposable project and connector fixtures."""

import csv
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import tomllib
import unittest

PACKAGE = Path(__file__).resolve().parents[1]


def run(*args, cwd=None, env=None, expected=0, timeout=40):
    proc = subprocess.run([str(arg) for arg in args], cwd=cwd, env=env, capture_output=True,
                          text=True, timeout=timeout)
    if proc.returncode != expected:
        raise AssertionError(f"{args[0]} exited {proc.returncode}, expected {expected}\n{proc.stdout}{proc.stderr}")
    return proc


def python(script, *args, **kwargs):
    return run(sys.executable, PACKAGE / script, *args, **kwargs)


def json_file(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


@contextmanager
def board_server(args, port):
    proc = subprocess.Popen([sys.executable, *map(str, args), "serve", "--port", str(port)],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        if proc.stdout.readline().strip() != f"http://127.0.0.1:{port}":
            raise AssertionError("board did not start")
        yield
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        proc.stdout.close()


class PackagedTools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="pstack-tools-")
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name).resolve()

    def test_compatibility_rejects_missing_behavior_and_path_escape(self):
        target = self.dir / "package"
        shutil.copytree(PACKAGE, target)
        shutil.rmtree(target / "skills/bro")
        check = target / "tools/check_package.py"
        err = run(sys.executable, check, "--write-catalog", expected=1).stderr
        self.assertIn("missing ['bro']", err)
        shutil.copytree(PACKAGE / "skills/bro", target / "skills/bro")
        delivery = target / "skills/poteto-mode/references/delivery.md"
        original = delivery.read_text()
        delivery.write_text(original.replace("## Autopilot stack", "## Another route"))
        err = run(sys.executable, check, expected=1).stderr
        self.assertIn("missing playbook sections ['Autopilot stack']", err)
        delivery.write_text(original)
        (self.dir / "local.txt").write_text("temporary test file", encoding="utf-8")
        skill = target / "skills/bro/SKILL.md"
        skill.write_text(skill.read_text() + "\nRead `../../../local.txt`.\n")
        err = run(sys.executable, check, expected=1).stderr
        self.assertIn("missing local target ../../../local.txt", err)

    def test_log_appends_after_missing_newline(self):
        out = self.dir / "decisions.tsv"
        out.write_text("time_utc\tdecision\twhy\tevidence\tresult\n2026-01-01\told\twhy\tref\t通过")
        script = "skills/show-me-your-work/scripts/log.py"
        args = [out, "--decision", "new", "--why", "reason", "--evidence", "sample", "--result", "ok"]
        python(script, *args)
        with out.open() as stream:
            rows = list(csv.reader(stream, delimiter="\t"))
        self.assertEqual([len(row) for row in rows], [5, 5, 5])
        self.assertEqual([row[1] for row in rows[1:]], ["old", "new"])
        out.write_text(out.read_text() + "torn\trow")
        before = out.read_bytes()
        self.assertIn("malformed record", python(script, *args, expected=1).stderr)
        self.assertEqual(out.read_bytes(), before)

    def test_role_configuration_is_valid_idempotent_and_scoped(self):
        script = "skills/setup-pstack/scripts/configure.py"
        config = self.dir / "roles.toml"
        config.write_text('version = 1\nbudget = "medium"\n[roles]\n'
                          'feature = {model = "gpt-6.2-sol", reasoning_effort = "low"}\n')
        dest = self.dir / ".codex/agents"
        args = ["--project", self.dir, "--config", config]
        unlisted = python(script, *args, expected=1)
        self.assertIn("--available", unlisted.stderr)
        args.extend(("--available", "gpt-6.2-sol"))
        self.assertIn("preview:", python(script, *args).stdout)
        self.assertFalse(dest.exists())
        python(script, *args, "--write")
        with (dest / "pstack-feature.toml").open("rb") as stream:
            data = tomllib.load(stream)
        self.assertEqual((data["model"], data["model_reasoning_effort"]), ("gpt-6.2-sol", "low"))
        with (dest / "pstack-arena-runners-3.toml").open("rb") as stream:
            runner = tomllib.load(stream)
        self.assertNotIn("model", runner)
        self.assertEqual(runner["model_reasoning_effort"], "high")
        unmanaged = dest / "owner-reviewer.toml"
        unmanaged.write_text('name = "owner"\n')
        self.assertIn("0 changes", python(script, *args, "--write").stdout)
        config.write_text(config.read_text() + 'arena-runners = ["inherit-parent"]\n')
        self.assertIn("retire .codex/agents/pstack-arena-runners-3.toml", python(script, *args, "--write").stdout)
        self.assertFalse((dest / "pstack-arena-runners-3.toml").exists())
        self.assertEqual(unmanaged.read_text(), 'name = "owner"\n')
        managed = dest / "pstack-feature.toml"
        managed.write_text('name = "user-owned"\n')
        self.assertIn("user-managed", python(script, *args, "--write", expected=1).stderr)
        self.assertEqual(managed.read_text(), 'name = "user-owned"\n')

    def test_worktree_audit_keeps_local_and_active_work(self):
        repo = self.dir / "repo"
        run("git", "init", "--quiet", "--initial-branch=main", repo)
        def git(*args):
            return run("git", "-C", repo, *args).stdout.strip()
        (repo / "file.txt").write_text("initial\n")
        git("add", "file.txt")
        git("-c", "user.name=Pstack Test Fixture", "-c", "user.email=pstack@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "fixture")
        clean = self.dir / "clean worktree"
        dirty = self.dir / "worktree with local changes"
        git("worktree", "add", "--quiet", "-b", "clean", clean, "main")
        git("worktree", "add", "--quiet", "-b", "changed", dirty, "main")
        (dirty / "file.txt").write_text("edited\n")
        (dirty / "scratch.txt").write_text("untracked\n")
        script = "skills/poteto-mode/scripts/worktree_audit.py"
        result = json.loads(python(script, "--base", "main", "--no-size", repo).stdout)
        by_branch = {item["branch"]: item for item in result["worktrees"]}
        self.assertEqual(by_branch["clean"]["classification"], "review-merged")
        self.assertTrue(by_branch["clean"]["base_ancestor"])
        self.assertEqual((by_branch["changed"]["tracked_changes"], by_branch["changed"]["untracked_files"]), (1, 1))
        self.assertEqual(by_branch["changed"]["classification"], "hold-local-work")
        result = json.loads(python(script, "--active", clean, "--no-size", repo).stdout)
        self.assertEqual(next(row for row in result["worktrees"] if row["branch"] == "clean")["classification"],
                         "hold-active")
        self.assertTrue((dirty / "scratch.txt").exists())

    def test_watcher_launcher_runs_only_read_commands(self):
        from shlex import quote
        script = PACKAGE / "skills/poteto-mode/scripts/watch-pr/watch-pr"
        gh = self.dir / "gh"
        fact = {"state": "MERGED", "mergeable": "UNKNOWN", "mergeStateStatus": "UNKNOWN",
                "reviewDecision": "", "headRefOid": "0" * 40, "headRefName": "test",
                "baseRefName": "main", "mergedAt": "2026-01-01T00:00:00Z", "isDraft": False}
        gh.write_text("#!/bin/sh\n"
                      '[ "$1 $2 $3 $4 $5" = "pr view 42 --repo sample/project" ] || exit 99\n'
                      f"printf '%s\\n' {quote(json.dumps(fact))}\n")
        gh.chmod(0o755)
        env = {**os.environ, "PATH": str(self.dir) + os.pathsep + os.environ["PATH"]}
        out = run(script, "--owner", "sample", "--repo", "project", "--pr", "42",
                  "--status-only", "--pretty", cwd=self.dir, env=env).stdout
        self.assertIn("#42", out)
        self.assertIn("merged", out)
        self.assertIn("cannot be combined", run(script, "--stack", "--queued-stack", expected=64).stderr)

    def test_benny_scopes_handoff_retries_and_writes(self):
        script = "skills/setup-benny/scripts/benny.py"
        config = self.dir / "benny.toml"
        shutil.copyfile(PACKAGE / "skills/setup-benny/references/templates/configuration.example.toml", config)
        state = self.dir / "benny.sqlite"
        args = ["--config", config, "--state", state]
        def benny(*command, expected=0):
            result = python(script, *args, *command, expected=expected)
            return json.loads(result.stdout) if not expected else result.stderr
        self.assertFalse(any(benny("validate")["writes"].values()))
        data = {"workspace": "WORKSPACE_ID", "channel": "REPORT_CHANNEL_ID",
                "message_ts": "123.000001", "thread_ts": "123.000001"}
        event = json_file(self.dir / "event.json", data)
        bad = json_file(self.dir / "bad.json", {**data, "channel": "UNRELATED"})
        self.assertIn("outside", benny("claim", "triage", bad, expected=1))
        self.assertFalse(state.exists())
        first = benny("claim", "triage", event)
        self.assertEqual(first["status"], "claimed")
        self.assertRegex(first["receipt"], r"^[a-f0-9]{48}$")
        self.assertEqual(benny("claim", "triage", event)["status"], "in-progress")
        outcome = json_file(self.dir / "result.json", {"outcome": "bug", "tracker": "https://example.invalid/issues/42"})
        self.assertEqual(benny("finish", first["receipt"], outcome)["status"], "completed")
        self.assertEqual(benny("claim", "triage", event)["status"], "completed")
        event_data = {**data, "triage": {**data, "author": "OTHER_USER", "marker": "[benny:bug]",
                                        "tracker": "https://example.invalid/issues/42"}}
        json_file(event, event_data)
        self.assertIn("eligible triage", benny("claim", "reproduce", event, expected=1))
        event_data["triage"]["author"] = "TRIAGE_APP_USER_ID"
        json_file(event, event_data)
        repro = benny("claim", "reproduce", event)
        self.assertIn(":reproduce:", repro["idempotency_key"])
        attempted = json_file(self.dir / "draft.json", {"outcome": "draft-opened",
                              "draft": "https://github.com/organization/project/pull/42"})
        self.assertIn("unapproved", benny("finish", repro["receipt"], attempted, expected=1))
        with sqlite3.connect(state) as db:
            db.execute("UPDATE jobs SET until=0 WHERE stage='reproduce'")
        retry = benny("claim", "reproduce", event)
        self.assertEqual(retry["idempotency_key"], repro["idempotency_key"])
        result = json_file(self.dir / "repro.json", {"outcome": "reproduced", "evidence": "Disposable test run"})
        self.assertIn("unknown", benny("finish", repro["receipt"], result, expected=1))
        self.assertEqual(benny("finish", retry["receipt"], result)["status"], "completed")

    def test_bot_board_routes_and_records_an_action(self):
        script = PACKAGE / "skills/make-bot-ui/scripts/board.py"
        cfg = json_file(self.dir / "actions.json", {"verify": "Run verification"})
        args = [script, "--actions", cfg, "--state", self.dir / "board.sqlite"]
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        with board_server(args, port):
            def request(method, path, headers=None, data=None):
                connection = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
                try:
                    connection.request(method, path, body=data, headers=headers or {})
                    response = connection.getresponse()
                    return response.status, response.read().decode()
                finally:
                    connection.close()
            status, page = request("GET", "/")
            self.assertEqual(status, 200)
            token = re.search(r'<script nonce="([^"]+)"', page)[1]
            headers = {"Content-Type": "application/json", "X-Board-Token": token,
                       "Origin": f"http://127.0.0.1:{port}"}
            event = {"action": "verify", "request": "12345678-abcd-efab-1234-123456789012"}
            self.assertEqual(request("POST", "/jobs", {**headers, "Origin": "https://example.invalid"},
                                     json.dumps(event))[0], 403)
            self.assertEqual(request("POST", "/jobs", headers, json.dumps({**event, "action": "unknown"}))[0], 400)
            one = request("POST", "/jobs", headers, json.dumps(event))
            two = request("POST", "/jobs", headers, json.dumps(event))
            self.assertEqual(one, two)
            claim = json.loads(run(sys.executable, *args, "claim").stdout)
            self.assertEqual(claim["action"], "verify")
            self.assertRegex(claim["receipt"], r"^[a-f0-9]{48}$")
            run(sys.executable, *args, "finish", claim["id"], claim["receipt"], "done", "--detail", "Evidence retained")
            jobs = json.loads(request("GET", "/state")[1])["jobs"]
            self.assertEqual([(item["status"], item["detail"]) for item in jobs], [("done", "Evidence retained")])

    @unittest.skipUnless(os.environ.get("PSTACK_FFMPEG"), "set PSTACK_FFMPEG to test MP4 rendering")
    def test_ketchup_video_has_readable_frame_and_burned_subtitle(self):
        ffmpeg = os.environ["PSTACK_FFMPEG"]
        colors = {"red": (230, 30, 20), "blue": (20, 30, 230)}
        for name, color in colors.items():
            (self.dir / f"{name}.ppm").write_bytes(b"P6\n128 62\n255\n" + bytes(color) * (128 * 62))
        deck = json_file(self.dir / "slides.json", [{"image": f"{name}.ppm", "caption": f"Now showing {name} evidence"}
                         for name in colors])
        video = self.dir / "recap.mp4"
        python("skills/ketchup-video/scripts/render.py", deck, video, "--ffmpeg", ffmpeg)
        for second, channel in ((1, 0), (3, 2)):
            frame = subprocess.run([ffmpeg, "-v", "error", "-ss", str(second), "-i", str(video),
                                    "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                   capture_output=True, check=True, timeout=20).stdout
            self.assertEqual(len(frame), 1280 * 720 * 3)
            sample = (200 * 1280 + 640) * 3
            self.assertGreater(frame[sample + channel], 150)
            self.assertTrue(any(value > 225 for value in frame[630 * 1280 * 3:]),
                            "no bright subtitle pixels found in the caption strip")


if __name__ == "__main__":
    unittest.main(verbosity=2)
