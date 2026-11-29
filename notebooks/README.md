# Cantus bundled notebooks

This directory ships ready-to-run Colab notebooks so you can experience the Cantus framework end-to-end without leaving the repo. Click the Open-in-Colab badges below to launch each notebook directly from the `v0.7.0` tag.

> **Looking for the NotebookLM corpus?** These are Colab *execution* notebooks, not NotebookLM sources. The NotebookLM corpus is the generated Markdown tree under [`docs/api/`](../docs/api/) — see [`docs/llms-txt.md`](../docs/llms-txt.md) for what to upload.

| Notebook | Audience | Purpose | Open in Colab |
| --- | --- | --- | --- |
| `task_template.ipynb` | End user (any first-time framework user) | Build your first agent in five cells: mount Drive → pick variant + install Cantus → write protocols → run agent → inspect EventStream. Pre-wired to `cantus_version="v0.7.0"`. | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.0/notebooks/task_template.ipynb) |
| `admin_setup.ipynb` | Administrator (operator who prepares shared resources) | One-time setup: mirror `google/gemma-4-E2B-it` and `google/gemma-4-E4B-it` to a Drive directory, verify the downloads, optional GPU smoke test. Run once before downstream users open `task_template.ipynb`. | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.0/notebooks/admin_setup.ipynb) |

## Recommended order

1. **Administrator runs `admin_setup.ipynb` once.** This mirrors the Gemma 4 weights onto your Drive (or a Shared Drive you share with downstream users at Viewer permission). Total download is ~26 GB across both variants.
2. **Each end user opens `task_template.ipynb`.** They mount the same Drive, point `model_root` at the directory the administrator populated, and start writing protocols.

`task_template.ipynb` defaults to `model_variant = "E4B"` (4B parameters). `E2B` (2B parameters) is available and labelled experimental.

> **Known limitation (OQ-015).** On Colab, 4-bit Gemma E2B through `mount_drive_and_load` produced no output on the default prompt path in every recorded run (an L4 and a T4, 12 turns per query): every reply was empty, so no tool was called and no answer was given. E4B, the default, has never been run on this path; the likely cause, seen in the code and in one L4 diagnostic (the cause on a T4 was not checked), does not depend on the variant, so it is expected to behave the same and more retries are not expected to help (inferred). Details: [Common errors, section 8](https://github.com/schola-cantorum/cantus/blob/main/docs/site/cookbook/errors.md). A fix is planned for a later release.

## Release-manager smoke notebooks

Two additional notebooks are **not** part of the end-user flow — they are hand-run gates for the release manager to exercise the multi-provider Tier 2 adapters against real provider endpoints before tagging a release. They need provider API keys in a local `.env` (never commit it) and `pip install 'cantus-agent[providers]'`:

- `multi_provider_smoke.ipynb` — OpenAI + Anthropic chat / stream / bridge-into-`Agent`.
- `multi_provider_smoke_batch2.ipynb` — Google Gemini + Groq + NVIDIA NIM chat / stream.

Both assert `cantus >= 0.5` and use the current framework API; run them by hand, not in CI (the automated multi-provider regression lives under `tests/providers/`).

## Open-in-Colab badge URLs (raw)

For embedding elsewhere:

- Task template: `https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.0/notebooks/task_template.ipynb`
- Administrator setup: `https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.0/notebooks/admin_setup.ipynb`

Replace `v0.7.0` with `main` to track the latest commit, or with any released tag to pin to a specific version.
