# Cost saver

A small plugin that cuts token spend with a few hooks and simple habits.

Author: Aman Talwar

## What it does

| Piece | Type | Effect |
| --- | --- | --- |
| `read_guard.py` | PreToolUse hook (Read) | Blocks whole-file reads of files over 200 KB, lockfiles, minified and generated files. Reads with a line limit always pass. |
| `prompt_nudge.py` | UserPromptSubmit hook | Adds a one-time tip per session for very long prompts or mechanical tasks. Never blocks. |
| `usage_log.py` | Stop hook | Logs token totals per session to `~/.cost-saver/usage.jsonl`. Local only. |
| `quick-explorer` | Subagent (Haiku) | Read-only lookups and summaries. |
| `quick-worker` | Subagent (Haiku) | Small mechanical edits. |
| `/cost-report` | Command | Shows recent usage by session and model. |

## Install

Try it locally:

```
claude --plugin-dir /path/to/cost-saver
```

To share it with a team, publish the folder in a plugin marketplace and install from there. Requires `python3` (standard library only).

## Settings

- `COST_SAVER_MAX_READ_KB`: file size cap for the read guard. Default 200.

## Habits that save the most

1. Default to a mid-tier model. Switch up only when it clearly struggles.
2. Use `opusplan` if you want the top tier for planning only.
3. Delegate lookups and mechanical edits to the Haiku subagents.
4. Start a fresh session when you change topics. Long contexts cost more on every turn.
5. Run `/compact` before a session gets large, and point to file paths instead of pasting content.
6. Keep project instruction files short. They load on every turn.
7. Disable MCP servers you aren't using. Each one adds tool definitions to every request.

## Limits

Hooks can't change the active model. Model routing here relies on subagent definitions and your own model settings. Hook support differs by surface, so check where your tools run them.
