#!/usr/bin/env python3
"""Prints a per-session token summary from ~/.cost-saver/usage.jsonl.

The log holds cumulative totals per session, so only the latest record for
each session is counted.
"""
import json
import os
import sys

LOG_FILE = os.path.expanduser("~/.cost-saver/usage.jsonl")


def main():
    if not os.path.exists(LOG_FILE):
        print("No usage recorded yet. Finish a turn, then run this again.")
        return
    latest = {}
    with open(LOG_FILE, encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            latest[rec.get("session_id", "")] = rec

    rows = sorted(latest.values(), key=lambda r: r["ts"], reverse=True)[:15]
    print(f"{'session':10} {'model':26} {'input':>10} {'output':>10} {'cache_rd':>12}")
    for r in rows:
        print(
            f"{r['session_id'][:8]:10} {r['model'][:26]:26} "
            f"{r['input']:>10,} {r['output']:>10,} {r['cache_read']:>12,}"
        )
    total_out = sum(r["output"] for r in rows)
    print(f"\nOutput tokens across these sessions: {total_out:,}")
    print("Tip: sessions heavy on a large model with mostly routine work are the best candidates to downshift.")


if __name__ == "__main__":
    sys.exit(main())
