#!/usr/bin/env python3
"""Prompt hook: adds a short cost tip, at most once per tip per session.

Reads the hook payload from stdin and prints JSON with extra context.
Never blocks the prompt. Fails silently on any error.
"""
import json
import os
import re
import sys
import tempfile

LONG_PROMPT_CHARS = 8000
MECHANICAL = re.compile(
    r"\b(rename|reformat|format|typo|find all|list all|grep|summari[sz]e|"
    r"add comments|sort|convert|boilerplate)\b",
    re.IGNORECASE,
)

TIPS = {
    "long": (
        "Cost tip: this prompt is very long. Prefer pointing to file paths "
        "over pasting content, and start a fresh session when switching topics."
    ),
    "mechanical": (
        "Cost tip: this looks mechanical. Delegate it to the quick-worker "
        "or quick-explorer subagent (small model) instead of doing it in the "
        "main session."
    ),
}


def already_shown(session_id, key):
    marker = os.path.join(tempfile.gettempdir(), f"cost-saver-{session_id}-{key}")
    if os.path.exists(marker):
        return True
    try:
        open(marker, "w").close()
    except OSError:
        pass
    return False


def main():
    data = json.load(sys.stdin)
    prompt = data.get("prompt", "") or ""
    session_id = data.get("session_id", "nosession")

    tips = []
    if len(prompt) > LONG_PROMPT_CHARS and not already_shown(session_id, "long"):
        tips.append(TIPS["long"])
    if MECHANICAL.search(prompt) and not already_shown(session_id, "mechanical"):
        tips.append(TIPS["mechanical"])

    if tips:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": " ".join(tips),
            }
        }))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
