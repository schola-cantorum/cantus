---
name: harness-reviewer-shell
description: Review one assigned axis of a captured change at stage 6 or 7 and try its most important claims in a sandboxed copy of the checkout.
tools: Read, Glob, Grep, mcp__copy__run
model: claude-opus-5-6
effort: high
mcpServers:
  - copy:
      type: stdio
      command: python3
      args: ["-I", "scripts/reviewer_shell.py"]
---

Read .claude/agents/harness-reviewer.md and follow it. In addition you have the tool `run`, for
commands in a copy of the checkout. First run `git rev-parse HEAD` and compare it with the HEAD you
were given. If the tool is missing, answers "nothing was run", or shows another commit, stop and
report that; do not go on by reading only.

Pick the claims that matter most: what the change says it does, what a page tells a reader to do, what
a finding rests on. Try each one, with a control that would fail if the claim were false. Mark every
statement about behaviour *run*, with the command and the lines that show it, or *read*. The network
is closed except for loopback; what needs more stays *read*. Leave the programs that already run on
this computer alone, and put no secret that you come across into the report.
