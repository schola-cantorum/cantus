# T-0101, stage 6

Three fresh `harness-reviewer`s, 2026-12-30, read only. The first read the ticket's diff on both axes, the second the fixes of that and of gate 1, the third the last wording. No high.

## First review: 6 medium, 10 low

| Finding | Disposition |
|---|---|
| The Discord issues of 0.7.2 that stand were missing (medium) | added: ticket, CHANGELOG, guide |
| Entries of the CHANGELOG have to end in the number of a pull request (medium) | checked at step 9 |
| OQ-027: "accepted" said more than the question about the tunnel (medium) | "the rule was confirmed", and what the question did not name |
| T-0102 left out four limits of the proposals; its reason did not name W-2 for stage 7 (2 medium) | restored |
| The guide lacked OQ-015 and OQ-019 (medium) | added |
| "Ended" and a login without a token; old upgrade advice on the Discord page; the TUI page's pointer to the CHANGELOG; numbers, quotes, commits; the list of version markers (10 low) | fixed |

## Second review, of the fixes: 2 P1, 8 P2

| Finding | Disposition |
|---|---|
| "Call `agent.run(text)`" on the bot pages: it returns a state, so the bot would not reply (P1) | fixed, and run: without a memory, and with one for each person |
| The serve page's `ssh -L` row asked for authentication and said that the page loads (P1) | both cases are told |
| Up to eight model calls for a message; a misplaced sentence in the CHANGELOG; who approves in step 8; which tree the suite ran on; a reading of OQ-027 that the user was not asked about; the Discord condition in the guide; small wording (7 P2) | fixed |
| In a LINE group the id of the writer can be missing, and a private memory can show in a group (P2, optional) | dropped: the pages are about a chat with the bot alone |

## Third review, of the last wording

Three points, taken in word for word and not reviewed again: a bot whose agent found no answer sends a sentence and not an empty reply; what helps on the serve page's `ssh -L` row with authentication on; a sentence on the Telegram page. Two zh-tw pages showed `**` because of a full-width mark before the closing of the bold, older than this release; found in the browser and fixed.

The log's advice at a refused `Host` names `localhost` first: moved to T-0078.

## Fourth review, before the release: the whole diff against `main`, 2026-12-30

A fresh reviewer, reported by the coordinating session, read this ticket's diff alone and merged onto the pull request of the three security fixes (#159), and ran what the pages advise: the bot advice, the `ssh -L` row with a real server, the statement on a login in the TUI's address. No high, no medium; no contradiction between the two. Not checked by it: the whole suite, rendered pages, other systems.

| Finding | Disposition |
|---|---|
| The zh-tw TUI page named 0.7.2 only as the version with known issues that remain; the English page names 0.7.3 too (low) | fixed |
| Trailing whitespace in `typed.py.txt` (low) | fixed; the script does the same |
| In a LINE group a private memory can show (low) | dropped before, see the second review |
