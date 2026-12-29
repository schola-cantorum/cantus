# Adversarial review, round 1: epic 0006 (who receives the token)

## Snapshot

- Branch `specs/0006-token-recipient`, HEAD `5831c3bc12d73d7ccc68b7ee4e9600c18459c65b`; working tree clean at dispatch and after the last result, and all hashes below unchanged then (checked by the parent). The commit was local until the pull request.
- Frozen prompt `review/prompt.md`, SHA-256 `220b20f16c0b0915c6298bd78f233be60f4bc5c881a27bd1937b253710e89e72`.
- Launch: four new `harness-reviewer` invocations through Claude Code's Agent tool on 2026-12-29, one axis each, none resumed or forked, no `model` argument. The transcripts record `claude-opus-5-6`. The dispatch carried the axis, the round, the commit, the hash of the prompt and the folder of the installed libraries.
- Tools: Read, Glob, Grep. The host injects project and user instructions and memory into reviewers (OQ-021).
- All four reported every required file as read. Their reports, word for word: `round-1-reports/`.

| File | SHA-256 |
|---|---|
| `.proj.specs/0006-token-recipient/spec.en.md` | `55ae75cfde1d64b3479029cc4091f9e51e00ef9df292135e1690e748999bf379` |
| `.proj.specs/0006-token-recipient/traceability.md` | `ab1bac5b7a4296665cc85e15f0c825f42d51d5529fd0ee9fa07fbd7093f4ed68` |
| `.proj.specs/0006-token-recipient/requirement.md` | `2bb5b1a8aa88a1114a21ac54a6f7e305dc5f5052f77be2f0f522b94e679f5f07` |
| `docs/adr/0019-no-token-over-http-by-default.md` | `72f4dcc08d2409044555a38ba74ba88c5719707f812729422083c25c287b6999` |
| `.proj.specs/0006-token-recipient/reports/probe/README.md` | `063b74a9f38cf278d6adb606a75566fc5f4a0f5120d923167521728b4b14ad87` |
| `.proj.specs/0006-token-recipient/reports/probe/probe.py` | `c5234c76b05c4cefb5a1275b8fcbaf5a61a1defed0b38e275e701c4fcdd66b5e` |
| `.proj.specs/0006-token-recipient/reports/probe/baseline.txt` | `5d66c63207406d572f9aa53b3014b56556e41c052c4741eb200ec9145688cbe8` |
| `.proj.specs/0006-token-recipient/reports/probe/prototype.txt` | `094fb7f382283d50f4b61e4ab15adba7e15b4d4559bca890492e9c64b51dfb8b` |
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

All four axes are complete, with **zero P0: round 1 passes the gate.** The parent revised the spec all the same and runs round 2: 28 P1, about 20 subjects after merging, among them rows that exclude each other, are more than tickets should settle.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness (C) | 0 | 4 | 16 |
| 2 Verifiability (V) | 0 | 13 | 10 |
| 3 Contract conflict (K) | 0 | 6 | 14 |
| 4 Red team (R) | 0 | 5 | 14 |
| **Total** | **0** | **28** | **54** |

Ids: the letter of the axis and the number in its report.

## What the parent ran

| Claim | Result |
|---|---|
| R3: a server that accepts and resets at once looks like one that is not there | **true.** 3000 connections with anyio 4.16.0: on Linux 82 %, on macOS 20 % ended as "All connection attempts failed", with `ConnectionResetError` or errno 22 as the cause; a closed port gives `ConnectionRefusedError`. Now only a refusal leads to `[::1]` |
| R1: masking whole values costs the keys | **true, smaller than feared:** a label of 900,000 characters and 999 edges take 0.32 s instead of 0.01 s for each refresh. The work is bounded now |
| C4, R4: Textual logs the message of a failed worker | read in Textual 8.2.8, `worker.py:375-381`, not run. AC-08 is narrowed, the page tells it, and it is a risk of its own |
| R6: the report of a failed worker has no place | the prototype takes the exception that is being handled, as Textual does; the harness now asks for the place |
| V4, V5, V8, V9, V17, V19, V23 (the harness) | all true of the harness of round 1; repaired: it counts connections, looks for lookups, a random variable, each pane, the exact lines and LEFT-OUT, runs the flag's cases on a build without the flag, and has a real `cantus serve` |

## Dispositions

Every finding is taken into the spec, the matrix or the harness, but for those in the last row.

| Findings | What changed |
|---|---|
| C3, V11, K2 | an empty host is neither this machine nor another computer (TR-28) |
| C1, V21, K9 | the four entry points: table in 2.2, TR-66 to TR-68, AC-17 |
| C2 | no variables with any client; masking only with a known token (TR-37, TR-51, AC-09) |
| C4, R4, V14 | TR-52 and AC-08 cover what the TUI writes |
| C5, C12, R6, R9, R10, V5, V20 | TR-38, TR-53 to TR-58 |
| C6, R5 | `SyntaxError` in TR-46 |
| C7, V15, R7, R8 | the written forms are listed in section 1, and no other is promised |
| C8, V10, V16, K16 | AC-07 compares with what 0.7.2 draws of the masked value; the known token is counted after its leading spaces |
| C9 | TR-43, TR-47, TR-48 |
| C10, C11 | TR-67; section 2.2 |
| C13, K7, K11, K19, R15 | TR-60, TR-69, TR-76, item 11 |
| C14, C15, K6, R12, R13, R14, R16, R17, R19 | TR-70, TR-72, section 4, the risks |
| C16, C17, K8, K14 | TR-73 |
| C18, V13, K12 | AC-16 says that it is stage 5, has a control and a limit |
| C19, R3, V12 | "refused" is defined; TR-06, TR-08, TR-15, TR-19 |
| C20, K15, K18, R18 | zones, letters, `ws` without a token, the parsed login; TR-77; versions in section 5 |
| R1 | TR-59 |
| R2, K1 | TR-71 keeps `NO_PROXY` for `curl` |
| R11 | TR-50, told on the page |
| V1, V2, V3, V18, K4 | section 5 and AC-15 |
| V4, V5, V8, V9, V17, V19, V23 | the harness; AC-06, AC-07 |
| V6, V7, K3 | AC-06: two runs that differ in the token only; a control for each protection |
| V22 | kind P is named in AC-10 and AC-14 |
| K5, K10 | the spec names both departures |
| K13 | the spec and the ADR say where the missing records are |
| K17 | the texts begin with `url`; the command adds `--` |
| K20 | "test interfaces" |
| Not taken: R9 in part (a later Textual with a replaced console), C19 in part (a connection made while the request is given up) | named in TR-58 and TR-19 as limits |

**The ADR's number.** ADR-0019 is taken by T-0072, so this epic's ADR is 0020 from here on. The frozen prompt keeps the old file name; the dispatch of round 2 names the new path.
