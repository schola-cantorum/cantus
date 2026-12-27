---
id: T-0073
title: Put Colab last in the documentation and mark it paused, and take the interactive manual off the site
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Documents, the documentation site's configuration and npm scripts, and their tests only. No change to cantus/ runtime behaviour or public API, to a workflow, to a dependency or to a notebook. The npm script change and the removed copy script get a short stage 7.
---

## Context

On 2026-12-27 the user decided two things, in the words the coordinating session relayed:

- 「Colab 的延緩做，並先在文件中標注暫時不支援最新版本，要給他就版本的使用，並且把線上文件中的順序移到後面」
- 「另外互動式文件可能需要重新思考怎麼做才行，這部分先在線上文件中拿掉，後面討論好再產出」

The documents presented Colab as the first and recommended way. In every recorded run there, 4-bit
Gemma E2B gave no output on the default prompt, and E4B was never run (OQ-015). The interactive manual
at `/interactive/` shows the v0.5.0 architecture.

## Deliverable

A. Colab:

1. A note at the top of the Colab quickstart (both languages), and briefly in `README.md`,
   `README.zhTW.md`, `notebooks/README.md` and `llms.txt`: versions after 0.7.1 are not supported on
   Colab for now, and Colab users stay on `cantus-agent==0.7.1`. It is true before and after 0.7.2 is
   released. The known limitation (OQ-015) stands next to it.
2. The order: last in "Getting Started"; the navigation's "Quickstart" and the first home button open
   the model API quickstart; Colab leaves the home buttons; in the READMEs it comes after
   installation, the desktop, serving and the model APIs. No page address changes.
3. Sentences elsewhere that present Colab as the main or recommended way are corrected, only where
   they are now wrong.

B. The interactive manual leaves the site: navigation, home buttons, the copy under
`docs/site/public/`, `scripts/sync_interactive.mjs` and its npm hooks. The source `docs/interactive/`
and the launcher `cantus-manual.html` stay, with a note that says why.

C. Added on 2026-12-27 by the coordinating session: a dated entry under OQ-015 with the user's decision
that v0.8.0 no longer waits for Colab.

Out of scope: `cantus/`, the notebooks, the Charter, ADRs, `CHANGELOG.md`, the TUI pages, the 0.7.2
migration guide.

## Acceptance criteria

1. Each page of A.1 names the pause and `cantus-agent==0.7.1`, and none says that 0.7.1 works on Colab.
2. The order of A.2 holds in both languages.
3. Every Colab link and the student notebook open the version the note names.
4. The built site holds no `/interactive/`; no page links it.
5. `tests/docs`, `npm run docs:build`, ruff, the dev-path guard and `verify-project.py` pass, and
   `docs/api/` equals its generator's output.
6. Stage 8: home page, sidebar and Colab page of the built site in a browser, both languages, wide and
   narrow.

## 給使用者（zh-TW）

- **Colab：** 文件開頭說明「暫停支援」，0.7.1 之後的版本不支援 Colab，要用就固定用 0.7.1；同時照實寫出
  0.7.1 在 Colab 上預期也不會有答案，請讀者改用模型 API 或桌面版。Colab 移到側邊欄「Getting Started」的
  最後一項，首頁和導覽列的第一個入口改成模型 API。
- **互動式手冊：** 從網站拿掉，原始檔留在 repo，等討論好再決定怎麼做。

做完之後，網站上找不到互動式手冊，Colab 頁的網址不變。

## Comments

- Stages 1 and 4: the user's decision above; one ticket.
- **For the 0.7.2 release (and later ones):** the release step usually moves every `v0.7.1` in the
  READMEs, `llms.txt` and the notebooks. The Colab links, the notes and `cantus_version` now stay at
  0.7.1; `tests/docs/test_colab_paused.py` fails if one moves.
- Left as they were, and why:
  - `CHANGELOG.md` (0.6.0) and `MIGRATION_v0.5.0_to_v0.6.0.md` name `/interactive/`: records of that
    release. The changelog is published on the site, but the address is plain text there, not a link.
  - `docs/site/cookbook/errors.md`, section 8: the full statement of OQ-015, still true.
  - `cookbook/tips.md`, `core/inspector.md`, `protocols/debug.md`: Colab is an example there, not the
    recommended way.
  - `core/agent.md`, `protocols/serve.md`: they name Colab as a fact that still holds.
  - The sidebar is in English in both languages, as before, so "(Colab, paused)" is too.
  - The notebooks' own text: no notebook changes in this ticket.
- "A fix is planned for a later release" leaves the short notes, because no release is named any more. The
  full statement in `cookbook/errors.md` keeps it.
- Committed statements that v0.8.0 waits for Colab, both records and left as written:
  `.proj.specs/0005-tui-availability/requirement.md:83-84` and
  `.proj.tickets/0002-serve-hardening/T-0066-discord-reconnect.md:129`. No page for readers says it.
- Stage 6: `.proj.specs/0000-maintenance/reports/T-0073/stage6.md`. Stage 8 (2026-12-27): the built site in
  Chromium at 1360 and 375 pixels; `/interactive/` answers 404; no horizontal overflow. Not covered: the
  published site, GitHub's and PyPI's rendering of the README, Colab.
- Test plan: `.proj.specs/0000-maintenance/reports/T-0073/test-plan.md`. Security report:
  `.proj.specs/0000-maintenance/review/security-T-0073.md`.
