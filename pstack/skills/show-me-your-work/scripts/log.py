#!/usr/bin/env python3
"""Append a decision to a TSV file on a local filesystem."""

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import fcntl
import os

HEADER = ("time_utc", "decision", "why", "evidence", "result")


def append(path, values):
    with path.open("a+", encoding="utf-8", newline="") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.seek(0)
        first = next(csv.reader(log, delimiter="\t"), None)
        if first is not None and tuple(first) != HEADER:
            raise ValueError("Existing file does not use the pstack decision-log header.")
        if first is not None:
            for row in csv.reader(log, delimiter="\t"):
                if len(row) != len(HEADER):
                    raise ValueError("Existing log contains an incomplete or malformed record.")
            log.seek(0, os.SEEK_END)
            end = log.tell()
            if end:
                last = os.pread(log.fileno(), 1, end - 1)
                log.seek(0, os.SEEK_END)
                if last not in (b"\n", b"\r"):
                    log.write("\n")
        writer = csv.writer(log, delimiter="\t", lineterminator="\n")
        if first is None:
            writer.writerow(HEADER)
        log.seek(0, os.SEEK_END)
        values = [" ".join(value.split()) for value in values]
        writer.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), *values])
        log.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    for name in HEADER[1:]:
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    try:
        append(args.log, [getattr(args, name) for name in HEADER[1:]])
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
