# T-0100, stage 6

One fresh `harness-reviewer` on `2946f60..c780355`, Spec and Standards, 2026-12-30; it ran nothing. No high, 4 medium, 14 low. All were taken in, S9 and T3 in the evidence.

| ID | Finding | Disposition |
|---|---|---|
| S1 (medium) | zh-tw TUI page: the bold of the item on `ssh -L` does not close, `**` is shown | fixed; the built pages were searched, none left |
| S2 (medium) | "another terminal" leaves out the folder and the Python environment, and the evidence did not show it | fixed; run again as the page says, and without each step (`second-terminal.txt`) |
| S3 (medium) | N1: one's own computer can change the network too | fixed on the page and in the guide's list of risks |
| S4 (medium) | the tunnel left open for a quick restart is a risk of its own, not recorded | recorded in OQ-027 as asked with the merge; the ticket's Comments say what the task had said |
| S5, S6, S7, T4 | records: which pages, what stands beside the table, T-0099's note, "by name" | fixed |
| S8, S9, S10 | step numbers not held; a red run that stops at the first missing sentence; C1, C5 and the serve page's row not held | fixed: one test for each sentence, step numbers and addresses compared; red again |
| S11 | the search for `ssh` misses `-NL`, `-L9000:…` and code blocks | fixed, with a test of the search |
| S12, S14 | what to do when it was too late; the order when work ends | fixed |
| S13 | "before the server goes" is unclear | "stops or leaves the network" |
| T1, T2, T3 | status, the words of the delegation, the commit of the evidence | fixed |

## Second review, of the fixes (`c780355..f6fd5b5`)

Another fresh `harness-reviewer`, Spec, 2026-12-30: no high, 1 medium, 6 low; all taken in. F1 (medium), OQ-027 called the tunnel decided: it says now that the user is still asked. F2, the search for `ssh` missed a host with a hyphen. F3 to F5, the pages: whose values, what to do when it was too late, the order on Telegram.
F6, the words of the delegation. F7, the evidence is committed with this. These fixes change pages and tests, so a third reviewer read their diff.

## Third review, of those fixes

A third fresh `harness-reviewer`, 2026-12-30: one finding. On Telegram, after another program had the port, the page did not say to wait until the port is free and the bot is ready, so the new `secret_token` could go to the same program. Its wording was taken in word for word, in both languages, and not reviewed again.
