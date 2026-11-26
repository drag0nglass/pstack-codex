#!/usr/bin/env python3
"""Validate Benny configuration and coordinate retry-safe report processing."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import secrets
import sqlite3
import time
import tomllib
from urllib.parse import urlsplit

STAGES = {"triage", "reproduce"}
OUTCOMES = {
    "triage": {"bug", "performance", "other"},
    "reproduce": {"reproduced", "not-reproduced", "verified-fix", "draft-opened", "blocked", "owned"},
}
STABLE_ID = re.compile(r"[A-Za-z0-9._-]{1,128}")
THREAD = re.compile(r"[0-9]{1,20}\.[0-9]{6}")


def is_id(value):
    return isinstance(value, str) and STABLE_ID.fullmatch(value) is not None


def verify(value, message):
    if not value:
        raise ValueError(message)


def url_scope(prefix, target):
    if not isinstance(target, str):
        return False
    base, candidate = urlsplit(prefix), urlsplit(target)
    return (
        candidate.scheme == "https" and candidate.netloc == base.netloc
        and candidate.path.startswith(base.path) and len(candidate.path) > len(base.path)
        and not any(part in {"..", "."} for part in candidate.path.split("/"))
        and "%" not in candidate.path
    )


def config_of(data):
    required = {"version", "repository", "default_branch", "feature_map", "control_skill",
                "test_environment", "ingestion", "source", "tracker", "limits", "writes"}
    verify(isinstance(data, dict) and set(data) == required and data["version"] == 1,
           "configuration must supply the version 1 fields")
    verify(isinstance(data["repository"], str)
           and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", data["repository"]),
           "repository must be OWNER/REPO")
    for key in ("default_branch", "control_skill", "test_environment"):
        verify(isinstance(data[key], str) and bool(data[key].strip()), f"missing {key}")
    feature_map = data["feature_map"]
    verify(isinstance(feature_map, str) and feature_map and not Path(feature_map).is_absolute()
           and ".." not in Path(feature_map).parts, "feature_map must be a project-relative path")
    verify(data["ingestion"] in ("manual", "event", "scheduled"), "unknown ingestion")
    source = data["source"]
    verify(isinstance(source, dict) and set(source) == {"workspace", "channel", "triage_identity"}
           and all(is_id(value) for value in source.values()), "invalid source or triage identity")
    tracker = data["tracker"]
    verify(isinstance(tracker, dict) and set(tracker) == {"project", "url_prefix", "bug_label", "performance_label"}
           and all(isinstance(value, str) and value.strip() for value in tracker.values()), "invalid tracker setup")
    url = urlsplit(tracker["url_prefix"])
    verify(url.scheme == "https" and url.hostname and url.username is None and url.password is None
           and url.path.startswith("/") and url.path.endswith("/") and not url.query and not url.fragment,
           "tracker URL prefix must be HTTPS and end with a slash")
    limits = data["limits"]
    verify(isinstance(limits, dict) and set(limits) == {"triage_minutes", "reproduce_minutes", "fix_minutes"}
           and all(type(value) is int and 1 <= value <= 240 for value in limits.values()), "invalid phase limits")
    writes = data["writes"]
    verify(isinstance(writes, dict) and set(writes) == {"tracker", "thread", "draft_pr"}
           and all(type(value) is bool for value in writes.values()), "all write policies must be true or false")
    return data


def coordinates(config, event, stage):
    verify(isinstance(event, dict), "event must be an object")
    source = config["source"]
    verify(event.get("workspace") == source["workspace"] and event.get("channel") == source["channel"],
           "event is outside the configured channel")
    root = event.get("thread_ts")
    verify(isinstance(root, str) and THREAD.fullmatch(root), "missing root thread timestamp")
    verify(event.get("message_ts") == root, "event must identify the original top-level report")
    if stage == "reproduce":
        verdict = event.get("triage")
        verify(isinstance(verdict, dict) and verdict.get("author") == source["triage_identity"]
               and verdict.get("workspace") == source["workspace"] and verdict.get("channel") == source["channel"]
               and verdict.get("thread_ts") == root
               and verdict.get("marker") in ("[benny:bug]", "[benny:performance]"),
               "no eligible triage verdict from the configured identity in this thread")
        if verdict.get("tracker") is not None:
            verify(url_scope(config["tracker"]["url_prefix"], verdict["tracker"]),
                   "triage tracker link is outside the configured destination")
    return f"{source['workspace']}:{source['channel']}:{root}"


def db_at(path):
    db = sqlite3.connect(path, timeout=15, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        report TEXT NOT NULL, stage TEXT NOT NULL, token TEXT NOT NULL UNIQUE,
        until INTEGER NOT NULL, result TEXT, PRIMARY KEY(report, stage))""")
    return db


def claim(db, config, event, stage):
    key = coordinates(config, event, stage)
    now = int(time.time())
    phase = "triage_minutes" if stage == "triage" else "reproduce_minutes"
    token = secrets.token_hex(24)
    work_deadline = now + config["limits"][phase] * 60
    deadline = work_deadline + (config["limits"]["fix_minutes"] * 60 if stage == "reproduce" else 0)
    db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute("SELECT until, result FROM jobs WHERE report=? AND stage=?", (key, stage)).fetchone()
        if row and row[1] is not None:
            return {"status": "completed", "report_key": key, "result": json.loads(row[1])}
        if row and row[0] > now:
            return {"status": "in-progress", "report_key": key, "lease_until": row[0]}
        db.execute(
            """INSERT INTO jobs (report, stage, token, until) VALUES (?, ?, ?, ?)
               ON CONFLICT(report, stage) DO UPDATE SET token=excluded.token, until=excluded.until""",
            (key, stage, token, deadline),
        )
        return {"status": "claimed", "stage": stage, "report_key": key, "receipt": token,
                "work_deadline": work_deadline, "lease_until": deadline, "idempotency_key": f"benny:{stage}:{key}"}
    finally:
        db.commit()


def result_of(config, stage, value):
    verify(isinstance(value, dict) and set(value) <= {"outcome", "tracker", "draft", "evidence"},
           "unexpected result fields")
    verify(value.get("outcome") in OUTCOMES[stage], "wrong outcome for this stage")
    if "tracker" in value:
        verify(url_scope(config["tracker"]["url_prefix"], value["tracker"]), "tracker link is outside the configured scope")
    if "draft" in value:
        prefix = f"https://github.com/{config['repository']}/pull/"
        verify(config["writes"]["draft_pr"] and url_scope(prefix, value["draft"])
               and urlsplit(value["draft"]).path.rsplit("/", 1)[-1].isdigit(), "unapproved draft PR")
    if value["outcome"] == "draft-opened":
        verify("draft" in value, "draft-opened requires a verified draft link")
    if "evidence" in value:
        verify(isinstance(value["evidence"], str) and len(value["evidence"]) <= 500, "invalid evidence summary")
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def finish(db, config, token, value):
    source = config["source"]
    db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute("SELECT report,stage,until,result FROM jobs WHERE token=?", (token,)).fetchone()
        verify(row and row[0].startswith(f"{source['workspace']}:{source['channel']}:"), "unknown or out-of-scope receipt")
        report, stage, deadline, result = row
        encoded = result_of(config, stage, value)
        if result is not None:
            verify(result == encoded, "completed result cannot be changed")
        else:
            verify(deadline >= int(time.time()), "lease expired")
            db.execute("UPDATE jobs SET result=? WHERE token=?", (encoded, token))
        return {"status": "completed", "report_key": report, "result": value}
    finally:
        db.commit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--state", type=Path, help="application-owned SQLite state file")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    begin = commands.add_parser("claim")
    begin.add_argument("stage", choices=sorted(STAGES))
    begin.add_argument("event", type=Path, help="connector-verified event envelope")
    end = commands.add_parser("finish")
    end.add_argument("receipt")
    end.add_argument("result", type=Path, help="secret-free outcome JSON")
    args = parser.parse_args()
    try:
        with args.config.open("rb") as stream:
            config = config_of(tomllib.load(stream))
        if args.command == "validate":
            out = {"status": "valid", "ingestion": config["ingestion"], "writes": config["writes"]}
        else:
            verify(args.state, "--state is required for claim and finish")
            if args.command == "claim":
                event = json.loads(args.event.read_text(encoding="utf-8"))
                coordinates(config, event, args.stage)
            with closing(db_at(args.state)) as db:
                if args.command == "claim":
                    out = claim(db, config, event, args.stage)
                else:
                    out = finish(db, config, args.receipt, json.loads(args.result.read_text(encoding="utf-8")))
        print(json.dumps(out))
    except (OSError, ValueError, TypeError, sqlite3.Error) as error:
        parser.exit(1, f"benny: {error}\n")


if __name__ == "__main__":
    main()
