#!/usr/bin/env python3
"""Inventory Git worktrees without deleting, fetching, or editing them."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess

GIT_ENV = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}


def git(repo, *args, required=True):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, env=GIT_ENV)
    if required and result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or f"git {args[0]} failed")
    return result


def discover(repo):
    raw = git(repo, "worktree", "list", "--porcelain", "-z").stdout
    for record in raw.split(b"\0\0"):
        fields = {}
        for line in record.split(b"\0") if record else ():
            name, _, value = line.partition(b" ")
            fields[name.decode("ascii")] = os.fsdecode(value)
        if "worktree" in fields:
            yield fields


def base_ref(repo, requested):
    refs = [requested] if requested else ["origin/HEAD", "origin/main", "origin/master", "main", "master"]
    for ref in refs:
        result = git(repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}", required=False)
        if result.returncode == 0:
            return ref, result.stdout.decode().strip()
    if requested:
        raise ValueError(f"base ref cannot be resolved: {requested}")
    return None, None


def size_kib(path):
    result = subprocess.run(["du", "-sk", str(path)], capture_output=True)
    if result.returncode:
        return None
    first = result.stdout.split(maxsplit=1)
    return int(first[0]) if first and first[0].isdigit() else None


def pr_index(repo, target):
    if not target:
        return {}
    result = subprocess.run(
        ["gh", "pr", "list", "--repo", target, "--state", "all", "--limit", "1000",
         "--json", "number,state,headRefName,isCrossRepository,url"],
        capture_output=True, text=True, cwd=repo, timeout=30,
    )
    if result.returncode:
        raise ValueError("GitHub PR lookup failed; rerun without --github-repo for a local-only audit")
    index = {}
    for item in json.loads(result.stdout):
        if not item["isCrossRepository"]:
            index.setdefault(item["headRefName"], []).append({k: item[k] for k in ("number", "state", "url")})
    return index


def inspect(repo, data, base, prs, active, measure_size):
    path = Path(data["worktree"])
    head = data.get("HEAD")
    branch = data.get("branch", "").removeprefix("refs/heads/") or None
    record = {
        "path": str(path), "branch": branch, "head": head, "base_ancestor": None,
        "tracked_changes": None, "untracked_files": None, "remote": None,
        "upstream": None, "ahead": None, "behind": None, "last_commit": None, "age_days": None,
        "size_kib": None, "pull_requests": prs.get(branch, []), "active": path.resolve() in active,
        "locked": "locked" in data, "prunable": "prunable" in data, "classification": "review",
    }
    if not path.is_dir() or not head or "bare" in data:
        return record
    status = git(path, "status", "--porcelain=v1", "-z", "--untracked-files=all", required=False)
    if status.returncode != 0:
        return record
    # A rename's old filename is a second NUL field without its own status.
    parts = iter(status.stdout.split(b"\0"))
    tracked = untracked = 0
    for field in parts:
        if not field:
            continue
        if field.startswith(b"?? "):
            untracked += 1
        else:
            tracked += 1
            if b"R" in field[:2] or b"C" in field[:2]:
                next(parts, None)
    record.update(tracked_changes=tracked, untracked_files=untracked)

    if base:
        merged = git(repo, "merge-base", "--is-ancestor", head, base, required=False).returncode
        record["base_ancestor"] = {0: True, 1: False}.get(merged)
    commit_time = git(path, "log", "-1", "--format=%ct", "HEAD", required=False).stdout.strip()
    if commit_time.isdigit():
        last = datetime.fromtimestamp(int(commit_time), tz=timezone.utc)
        record["last_commit"] = last.isoformat()
        record["age_days"] = (datetime.now(timezone.utc) - last).days

    if branch:
        upstream = git(path, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}", required=False)
        ref = upstream.stdout.decode().strip() if upstream.returncode == 0 else "origin/" + branch
        counts = git(path, "rev-list", "--left-right", "--count", f"{ref}...HEAD", "--", required=False)
        if counts.returncode == 0:
            record["behind"], record["ahead"] = map(int, counts.stdout.split())
            record["remote"] = "published" if record["ahead"] == 0 else "unpublished"
            record["upstream"] = ref
        else:
            record["remote"] = "no-upstream"
    else:
        record["remote"] = "detached"
    if measure_size:
        record["size_kib"] = size_kib(path)
    if record["active"] or record["locked"]:
        record["classification"] = "hold-active"
    elif tracked or untracked or record["ahead"]:
        record["classification"] = "hold-local-work"
    elif any(pr["state"].upper() == "OPEN" for pr in record["pull_requests"]):
        record["classification"] = "hold-open-pr"
    elif branch and (record["base_ancestor"] or any(pr["state"].upper() == "MERGED" for pr in record["pull_requests"])):
        record["classification"] = "review-merged"
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("-b", "--base", help="compare against this existing commit or ref")
    parser.add_argument("--github-repo", help="optionally read PR state via gh for OWNER/REPO")
    parser.add_argument("--active", type=Path, action="append", default=[], help="worktree used by a current chat or process")
    parser.add_argument("--include-main", action="store_true")
    parser.add_argument("--no-size", action="store_true")
    args = parser.parse_args()
    try:
        repo = args.repo.resolve(strict=True)
        refs = list(discover(repo))
        base, oid = base_ref(repo, args.base)
        prs = pr_index(repo, args.github_repo)
        active = {path.resolve() for path in args.active}
        records = [inspect(repo, entry, oid, prs, active, not args.no_size)
                   for entry in refs[int(not args.include_main):]]
        records.sort(key=lambda row: (-(row["size_kib"] or 0), row["path"]))
        print(json.dumps({"base": base, "base_oid": oid, "worktrees": records}, indent=2))
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"worktree audit: {error}\n")


if __name__ == "__main__":
    main()
