---
status: accepted
date: 2026-12-29
---

# `cantus tui` sends no token over `http://` to another computer unless it is allowed

`cantus tui` and `IntrospectionClient` send a bearer token or an API key at every refresh. Over `http://` anyone on the
way can read it, and whoever the name in the address leads to receives it. `cantus serve` has no `https` of its own, so a
teacher who watches a class server in the local network uses `http://`.

We decided that a client with a token refuses an `http://` address of another computer, before any lookup or connection,
and says in one line how to allow it: `--allow-token-over-http`, in Python `allow_token_over_http=True`. "Another computer"
is every host but `localhost` and a loopback IP literal, the rule of `cantus serve`, except that an address with a zone
(`[::1%lo0]`) counts as another computer and an address without a host as neither. Without a token nothing changes. It
ships in 0.7.3, the last release for Python 3.10 and 3.11.

A committee of five models decided it (`.proj.specs/_reports/committee-2026-12-29-before-0003/`, D5, which reaches `main` with T-0079); the status `accepted` takes effect
when the user merges the pull request that brings this record. Behaviour and rows: `.proj.specs/0006-token-recipient/`.

## Enforcement

`tests/tui/test_no_token_over_http.py` checks that nothing is sent without the permission, with a listener for everyone who must not get the token, and that
the permission is off by default in all four entry points. `tests/tui/test_which_server.py` checks who receives a token on this
computer, and `tests/tui/test_this_machine.py` that the rule is the one of `cantus serve`, but for the two exceptions above.

## Considered options

- **A warning on the screen.** Rejected: the first request has already sent the token.
- **Documentation only.** Rejected: whoever types `http://` for `https://` does not know that there is something to read.
- **Keep the first address, or stop when it changes.** Rejected: it trusts the first lookup and leaves the token readable.
- **Only from 0.8.0 on.** Rejected: users of Python 3.10 and 3.11 would never get it.
- **An environment variable that allows it.** Rejected: one that stays set allows it where nobody thinks of it.
