---
id: T-0100
title: The pages tell of the six accepted risks of epic 0006, and the epic closes
epic: 0000-maintenance
status: done
blocked_by: [T-0099]
lightweight_reason: Sentences on documentation pages, in the CHANGELOG and the 0.7.3 guide, text tests under tests/docs, and records. No change in cantus/, to a workflow, a dependency or a guard script.
---

## Context

The close-out of epic 0006 (T-0099) left six chains, N1 to N6 (`.proj.specs/0006-token-recipient/review/chain-analysis.md`), for the user. On 2026-12-30 the coordinating session asked, among other points:
「接受六種剩下的風險，其中四種開 T-0100 寫進頁面。」, with 「都照建議嗎？」 at the end. The user: 「都照建議」. The question whether anybody in a class reaches a shared computer by `ssh` stood beside it, with the word that silence is taken as no; the user did not speak of it.

## Deliverable

1. N1: the address of a class server can belong to another computer later. Leave the TUI before the server goes; the flag does not go into an alias.
2. N2: `ssh -L` is not for a computer that others use as well, and `ssh` can end by itself. The serve page's command gets the form of the TUI page.
3. N3: the LINE, Telegram and Discord pages say to leave the TUI before the bot is restarted. LINE and Telegram: close the tunnel before each restart on a computer that others use, and open it again after (see Comments).
4. N4: on Windows a server can be kept busy on purpose.
5. The three bot pages: no Tool for the agent of a bot that one would not hand to a stranger.
6. OQ-027 has a number, the user's words and a "reopens when" for each of N1 to N6. The chain analysis and the close-out report say that they were answered. Epic 0006 is closed.

## Acceptance criteria

1. Both languages of each page say it, in sentences that a student understands; the CHANGELOG and the 0.7.2 to 0.7.3 guide say it where they speak of the same thing.
2. The command on the serve page was run: the page opens at the address given there, its `POST` is refused without the entry and passes the check with it, and `ssh` ends when the port is taken.
3. Text tests hold the new sentences.
4. The numbers of OQ-027 are complete, and no document says any more that the six wait.

## 給使用者（zh-TW）

把你接受的六種風險寫成學生看得懂的提醒，並正式關閉 epic 0006：

- 老師：server 關掉之前先離開 TUI，因為同一個 IP 之後可能換成別台電腦在用。
- 用 `ssh -L`：只連沒有別人在用的電腦；`ssh` 會自己斷線，斷線時先離開 TUI。
- LINE、Telegram、Discord 三頁：重新啟動 bot 之前先離開 TUI；LINE 和 Telegram 的電腦如果也有別人在用，還要先關掉 tunnel，之後再打開。**這一點和你原本同意的不同，請在合入時確認**：原本是每次都關，但重開 tunnel 會換網址，每改一次程式就要重設 webhook，所以委員會建議只有自己在用的電腦可以開著，並寫明風險。
- 三頁也提醒：你不會交給陌生人使用的 Tool，就不要給 bot 的 agent。

只改文字和檢查文字的測試，cantus 的行為不變。

## Comments

- N5 and N6 are told on the TUI page, in the guide, and N5 in the CHANGELOG as well, since T-0088 and T-0089; nothing is added for them.
- **The tunnel at a restart.** The task said to close it every time. A new tunnel has a new URL, so the webhook would have to be set after every change of the program, and the user had not been told. The committee: every time on a shared computer only, 5 to 0. The user confirms it at the merge.
- Run on macOS: the serve page's `ssh` command (`forward.txt`), and trying `answer()` in a second terminal while the bot runs, with the page's own command, from a shell that goes to the folder, activates the environment and sets the variables (`second-terminal.txt`; without the variables of step 2 the import fails). N2 and the client's part of N1 and N3 were run at the close-out (`.proj.specs/0006-token-recipient/reports/close-out/chains.txt`).
- **Not run:** N1 with two computers; N4 (Windows); whether a program can take the port in the moment of a restart; a real tunnel, LINE or Telegram.
- The bot pages' sentence on Tools is general advice. The Google Chat page does not get it: it shows no agent, and that bot cannot reply.
- Stage 6: `.proj.specs/0000-maintenance/reports/T-0100/stage6.md`. Stage 7 does not run: no workflow, dependency, guard script or permission changes.
