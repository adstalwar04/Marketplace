#!/usr/bin/env python3
"""Tool guard: blocks whole-file reads of large or low-value files.

A read is allowed when it passes a line limit. Override the size cap with
the COST_SAVER_MAX_READ_KB environment variable (default 200).
"""
import json
import os
import sys

MAX_KB = int(os.environ.get("COST_SAVER_MAX_READ_KB", "200"))
LOW_VALUE_SUFFIXES = (".min.js", ".min.css", ".map", ".lock", "-lock.json", ".svg")
LOW_VALUE_NAMES = ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock")


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))


def main():
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input", {}) or {}
    path = tool_input.get("file_path", "")
    if not path or tool_input.get("limit"):
        return

    name = os.path.basename(path)
    if name in LOW_VALUE_NAMES or name.endswith(LOW_VALUE_SUFFIXES):
        deny(
            f"{name} is generated or low-value and expensive to read in full. "
            "Search it with Grep or read a small range using offset and limit."
        )
        return

    try:
        size_kb = os.path.getsize(path) / 1024
    except OSError:
        return
    if size_kb > MAX_KB:
        deny(
            f"{name} is {size_kb:.0f} KB, over the {MAX_KB} KB cap. "
            "Use Grep to locate the section, then read it with offset and limit."
        )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
