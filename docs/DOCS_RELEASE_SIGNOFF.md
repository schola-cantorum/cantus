# Documentation release sign-off

The documentation toolchain builds the site and generates the NotebookLM corpus, and CI checks the build and keeps `docs/api/` in sync. The steps below are the ones a machine cannot finish for you. Work through them before announcing a documentation release; tick each box once you have done it, not once you intend to. Only the maintainer ticks and signs; others may gather the evidence.

This is an operator runbook, kept in English only.

## Sign-off checklist

- [ ] **Bind the site on Cloudflare Pages.** In the Cloudflare Pages dashboard, connect the `schola-cantorum/cantus` repository, set the build command to `npm run docs:build`, and set the output directory to `docs/site/.vitepress/dist/`. The repository ships the buildable site but no deployment automation, so this binding is manual and one-time. Confirm a deploy succeeds and the published URL serves both `/` and `/zh-tw/`.

- [ ] **Upload the corpus to NotebookLM.** Upload the generated `docs/api/` Markdown tree as NotebookLM sources (optionally with `docs/llms-txt.md` for context), then share the notebook with the people who need it. The repository only produces the corpus; creating and sharing the notebook is a manual step. Do not upload `notebooks/` — those are Colab execution notebooks, not corpus.

- [ ] **Accept the Traditional Chinese translation.** The `docs/site/zh-tw/**` pages pass the automated zh-TW prose gate, but only a Traditional Chinese reader can judge whether they read naturally for teachers and students. Read the changed zh-TW pages and confirm the wording is right.

- [ ] **Open the site in a browser.** Click through the built site in both languages. The automated gates do not look at the rendered pages — confirm with your own eyes that they render and the links work.

- [ ] **Type each quickstart's commands.** In an empty folder and a clean shell, type them in the order of the page, exactly as written. Set `UV_FIND_LINKS` (for `pip`, `PIP_FIND_LINKS`) to the folder of the wheel to be released, so that they install that one, and check the installed version. A page that pins an older version on purpose (Colab, 0.7.1) is typed with its own pin. Name what did not run, and what failed.

- [ ] **Check the version markers.** The version to be released is a plain `X.Y.Z` (no `.devN`), and the tag will be `v` and that version: `release.yml` stops anything else, but when a GitHub release starts it, the tag exists already. A run on a tag or a branch from before T-0093 has no such check: there only the approval of `pypi` is left. The version stands in `pyproject.toml`, `cantus/__init__.py`, `README.md`, `README.zhTW.md`, `llms.txt`, `SECURITY.md`, `AGENTS.md`, and `docs/site/protocols/serve.md` and `docs/site/tui.md` with their zh-tw mirrors; the four channel pages and `docs/site/protocols/adapters.md`, with their mirrors, say what a version still cannot do; `docs/README.md` names the newest migration guide. History, minimum versions and deliberate pins (Colab, 0.7.1) keep theirs.

- [ ] **Look at the tools that publish.** `release.yml` runs fixed versions only; a release goes on with them unless one has a known fault or is too old for PyPI. To raise them, on a ticket of its own before the tag:
  - Build tools: the command in `.github/release-tools.in`. Actions: the commit of the new release, its version in the comment.
  - The image of `pypa/gh-action-pypi-publish`: take the commit of the new release (`gh api repos/pypa/gh-action-pypi-publish/commits/vX.Y.Z --jq .sha`), then the digest of the image with that commit as its tag (`docker buildx imagetools inspect ghcr.io/pypa/gh-action-pypi-publish:<commit>`). Write both into the two upload steps. Read `twine-upload.sh` of that commit: every input that it uses has to stand in `with:`.
  - Then run `gh workflow run release.yml --ref <branch> -f target=testpypi`. It counts when the upload succeeds and the files on test.pypi.org show their attestations. TestPyPI takes a version only once.

  When the release run itself fails, look first at what PyPI has received. If nothing is there and the cause was outside, run the failed jobs again. A change of the workflow needs a new version: the old tag runs the old workflow.

- [ ] **Read the accepted risks again.** OQ-026, OQ-027 and OQ-028 in `.proj.specs/OPEN-QUESTIONS.md` say what the user accepted and what reopens it. For every row, check whether its condition holds now, and for OQ-027 whether its deadline has passed. If so, it goes to the user before the release.

- [ ] **Confirm the documentation-layout decisions still hold.** Check that superseded legacy `docs/` pages remain redirect stubs (not re-grown duplicates) and that the `llms.txt` references in `docs/llms-txt.md` still point at real files. These are judgement calls that drift silently if no one watches them.

The interactive manual is not published at present, so it has no step here; see [`docs/interactive/README.md`](interactive/README.md).
