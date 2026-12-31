# Adversarial review, round 2: epic 0006 (who receives the token)

## Snapshot

- Branch `specs/0006-token-recipient`, HEAD `5ee1a3c1421443376c5f4e23a97e52a55d9765f9`; working tree clean at dispatch and after the last result, and all hashes below unchanged then (checked by the parent). The commit was local until the pull request.
- The same prompt, byte for byte: `review/prompt.md`, SHA-256 `220b20f16c0b0915c6298bd78f233be60f4bc5c881a27bd1937b253710e89e72`. The code baseline is that of round 1.
- Launch: four new `harness-reviewer` invocations on 2026-12-29, one axis each, none resumed or forked, no `model` argument; the transcripts record `claude-opus-5-6`. Beside what round 1 had, the dispatch said that the ADR is number 0020 now and that the records of round 1 are not to be opened; the transcripts show that nobody did.
- All four reported every required file as read. Their reports, word for word: `round-2-reports/`.

| File | SHA-256 |
|---|---|
| `.proj.specs/0006-token-recipient/spec.en.md` | `dd4bfc420bf0ebe1f5bb6c1c5cacc103cce93b6486a0940945bfd2ef3fb82130` |
| `.proj.specs/0006-token-recipient/traceability.md` | `186e74cb78c32daa45d62980785444915805e66261864bcce9cec2d9a4172e26` |
| `.proj.specs/0006-token-recipient/requirement.md` | `bb978e79d1be3ce63455fa77fbbc1e366764e5dc1cb6c0effb7f5b60cd0665bc` |
| `docs/adr/0020-no-token-over-http-by-default.md` | `6b41c23c13da4554d5eed49f00fea7da3461356f7358bd6af1666673e64129e1` |
| `.proj.specs/0006-token-recipient/reports/probe/README.md` | `570bff682250d26de9e56c794a826e72310315a80ac71196c30a6997ca636e75` |
| `.proj.specs/0006-token-recipient/reports/probe/probe.py` | `ec3bc6b7f020bd900e24002ea233b556ebce56a0e373e39636661dd636ec2a14` |
| `.proj.specs/0006-token-recipient/reports/probe/baseline.txt` | `9314765fe80547372c4d9debe0e969e5bcd781babe8112aa4293aa00b701fa35` |
| `.proj.specs/0006-token-recipient/reports/probe/prototype.txt` | `e1ba0bfaf3b5cb689e3fb0c4b76d35e85160ba34a7b058bb0c9eeea18eeaba6f` |
| `.proj.specs/0006-token-recipient/review/prompt.md` | `220b20f16c0b0915c6298bd78f233be60f4bc5c881a27bd1937b253710e89e72` |
| `AGENTS.md` | `26b132139a5f67ba08ba5c95c5149dad2294af215c17094f5ee128723e11ad87` |
| `CONTEXT.md` | `4065017816f32908064873832e59c90ca65fef484b899bf4c94ec7da86f0487e` |
| `docs/adr/0018-stage-8-runs-the-real-process.md` | `edbb132d4ae04e154212abccc2343a7c6371d979ae0a5279910187066d26d4a0` |
| `docs/adr/0013-release-gate.md` | `858ec96242ff48964bbb4b3d9085529b7cd9dec04fff06685dd3503f5b35001e` |
| `docs/adr/0002-base-exception-guard-scope.md` | `3b2e4f239e9daeab43013b268a0ef47e1c01172b0c53018dcea96985012bfe8c` |
| `docs/agents/review.md` | `1acfbeeb8328c81741094c3b84bdf7c7688ada14e1bdca9bca10d29b72f127a5` |
| `docs/agents/workflow.md` | `3e0030c5714c80d5006e445286caa8968c9e5935211bc4e525d36276d0a9e1ac` |
| `.proj.specs/_reports/committee-2026-12-29-epic-0006/README.md` | `6e53318d06ea1d07c3e046e3da33bf165089d94eb2cff291404fd2819940cad9` |
| `.proj.specs/OPEN-QUESTIONS.md` | `45d8ab9ede97e8d834535158ef6ed0a69df1f67c528370ba983f1df4f3e7d0f7` |
| `cantus/tui/client.py` | `8f0eda5050efea152e1b7845e916f2ca11a5cfbd449bdca9b6e4129b71ef7c3c` |
| `cantus/tui/_tls.py` | `96dffa768bf83b989b468c5f19807e23aa18ccc31421cc9e9b7c181a9762b9be` |
| `cantus/tui/_text.py` | `7ebfbd8554ea8015b63017e615602f6940be5807354cb11265b5b24274d676eb` |
| `cantus/tui/__init__.py` | `aeac01a0de10bda05ae12016cce6c10b1629859f71fbd36274575b0283671761` |
| `cantus/tui/app.py` | `c1bb6ee32e24a20bc965225721be4298721b0514be4dcca95a30b7a39753e0b8` |
| `cantus/tui/widgets.py` | `9e8636210fbcb8dfe5208457f177d232ba4abdd62f05f649426572b865b5d149` |
| `cantus/cli.py` | `feed179c7d117369785cf7c69a7ea68c6be2620cc712ccb0cb9b9fb951a03a78` |
| `cantus/serve/_guard.py` | `0ec753d0094b4fcaec83e7aca924ad96c3295332f0578d6e9ce9d6840acb8fe5` |
| `tests/tui/test_no_secret.py` | `d0a65f406145be75e4e316f8bf0b0817a82d541fcae1dd45ba5b5f704b76129b` |
| `tests/tui/test_crash.py` | `dbfdfbb1585351649a6b083eb9ce6e35585e3c2790c54f73dd23fcb302156edc` |
| `tests/tui/leaks.py` | `6815e8ba1d795328c59b67d65e3a24ad92887923d1bfb3f98adaccb2cc76b733` |
| `docs/site/tui.md` | `e56e6dd024cb8ecbe0d9d4c0fa19a397b7d58556b2fab4d61387cb12589bf23c` |
| `pyproject.toml` | `02adc0a3e8fd28126776ab4c3df7eb0cd15d7a64435c2f03fbe9cb44371a1005` |

## Result

All four axes are complete, with **zero P0: stage 3 passes.** The spec, the matrix and the requirement are frozen at this commit.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness (C2) | 0 | 1 | 12 |
| 2 Verifiability (V2) | 0 | 4 | 15 |
| 3 Contract conflict (K2) | 0 | 1 | 10 |
| 4 Red team (R2) | 0 | 2 | 10 |
| **Total** | **0** | **8** | **47** |

Ids: the axis and the number in its report. (K2 and R2 here are axes, not the chains of epic 0002.)

**Size signal.** Eight P1, six different ones, go into tickets; the threshold is more than five. The question whether to split goes to the user with the pull request. The main session recommends not to split. The six concern one rule for `[::1]`, two details of the masking, the harness (repaired on this branch), the version on the pages and one kind of crash; none changes who receives the token by default. Against it: the readings that settle them were seen by the main session and
one `harness-challenger` only, not by reviewers. A split into "who receives it" (T-0086, T-0087) and "what is drawn" (T-0085, T-0088) would let them be reviewed, for one more round of all stages before 0.7.3. **The user's answer, 2026-12-29: no split** (「五張票照順序做，不拆 epic」, 「都照建議並核准合入」; the question is in `../ticket-rules.md`, section 1).

| P1 | Findings |
|---|---|
| 1. After a deadline at `127.0.0.1`: `[::1]` or not | C2-1, V2-1, K2-1 (R2-9 as P2) |
| 2. The check of the masking's cost lets the forbidden way pass | V2-2 |
| 3. Section 5 claims whole rows of which the harness runs a part | V2-3 |
| 4. A token of digits in a count: `***` or `?` | V2-4 |
| 5. The pages must say from which version on; older ones still need the old advice | R2-1 |
| 6. Textual's own errors about CSS would lose their text | R2-2 |

Where each finding goes and how it is settled: `../ticket-rules.md`, sections 2 and 5.

**Changed after the freeze:** the harness and its records (`../reports/probe/README.md` says what), and two sentences in ADR-0020 for K2-2 and K2-9. The spec, the matrix and the requirement are as the reviewers read them.
