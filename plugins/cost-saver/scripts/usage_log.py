#!/usr/bin/env python3
"""Stop hook: appends one token-usage summary per session turn to a local log.

Log location: ~/.cost-saver/usage.jsonl. Nothing leaves the machine.
Totals are computed from the session transcript, de-duplicated by message id.
"""
import json
import os
import sys
import time

LOG_DIR = os.path.expanduser("~/.cost-saver")
LOG_FILE = os.path.join(LOG_DIR, "usage.jsonl")


def summarize(transcript_path):
    seen = set()
    totals = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    model = ""
    with open(transcript_path, encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            msg = entry.get("message") or {}
            usage = msg.get("usage")
            if entry.get("type") != "assistant" or not usage:
                continue
            msg_id = msg.get("id") or entry.get("uuid")
            if msg_id in seen:
                continue
            seen.add(msg_id)
            model = msg.get("model", model)
            totals["input"] += usage.get("input_tokens", 0) or 0
            totals["output"] += usage.get("output_tokens", 0) or 0
            totals["cache_read"] += usage.get("cache_read_input_tokens", 0) or 0
            totals["cache_write"] += usage.get("cache_creation_input_tokens", 0) or 0
    return model, totals


def main():
    data = json.load(sys.stdin)
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    model, totals = summarize(path)
    os.makedirs(LOG_DIR, exist_ok=True)
    record = {
        "ts": int(time.time()),
        "session_id": data.get("session_id", ""),
        "model": model,
        **totals,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
