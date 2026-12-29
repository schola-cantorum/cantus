# T-0088: the challengers' objections and the answers

## Draft 1

`harness-challenger` (fresh context), 2026-12-29. It read files and ran nothing. Verdict: conditional; the masking of the panes and of `FetchResult.error` holds up, the report did not. The objections are given in substance. The coordinating session has the report as returned, with one input that is not repeated here: it says how to make a short message slow to colour, which is a weakness of Rich's own. **No objection is set aside in full.**

| Objection | Accepted | What came of it |
|---|---|---|
| **O1** A limit of 2,000 characters does not bound the time: a short message can take very long to colour | yes; measured by the coordinating session | messages get no colours (point 5). The limit is 10,000 now |
| **O2** A mistake in CSS can print most of the token, because Textual's drawing cuts the line first | yes | the drawing goes; the fields are masked, then cut (point 6, row 18) |
| **O3** That drawing has no limit at all | yes | the same |
| **O4** LEFT-OUT for a circle takes away the report of `raise e from e`, which works today | yes | only the link that closes a circle is cut, and the rest is drawn (point 7, row 15) |
| **O5** The limits, the circle and the unmasked `panic()` are for the user, before any test | yes | the first section of the plan |
| **O6** Measurements that did not show what they said: one object a thousand times in a group, no frames, one version of Rich, numbers in no file | yes | measured again with members that were raised, on Rich 14.2.0 and 15.0.0; every number is in `probes/` |
| **O7** `k7-costly-answer` had never passed on 3.10 | yes | it passes there: beside the others, and three times alone |
| **O8** Row 5 could pass a product that masks the whole value first | yes | the counting `str` refuses every other way to read it, and counts at the pane |
| **O9** A cut message did not always say so, or ended inside an escape | yes | cut by the function that escapes; row 14 |
| **O10** The common budget went to the wrong texts; notes of a cause are never drawn | yes | draft 2 had none; it has one again since P3, five times as large. All notes of an exception share one limit. Row 12 says what Rich leaves out |
| **O11** The arrow under a `SyntaxError` moved | yes | it follows its place in the masked line |
| **O12** The header of the Inspector can stay old | yes | it is compared as drawn; row 2 |
| **O13** Rows 13 and 17 are red in part | yes | both are R rows |
| **O14** Row 6: no such test exists for 0.7.2, and no systems were named | yes | an R row with its systems |
| **O15** Parts of TR-48, the edges, TR-52 without a row | yes | row 9; TR-52 is named |
| **O16** Rich draws no members of a group on 3.10 | yes | row 12, and beside the harness |
| **O17** `[brackets]` hold for `exit(message=…)` only | yes | row 16 |
| **O18** A subclass of the client that makes its own `FetchResult` is drawn unmasked | in part | the page says so. Masking there would touch the fixed texts, which must stay; and such a client is one of one's own (TR-50) |
| **O19** The mask was asked for outside the guard | yes | it cannot fail any more: point 8, row 11 |
| **O20** Reports that Python prints itself are not ours | yes | named on the page |
| **O21** Masking tells whether a guess was right, also for numbers | yes | the page's advice, and the user's section |
| **O22** A token with an invisible mark inside does not look split | yes | the page does not say that it does |
| **O23** Rows 1, 2 and 8 need a sharper check | yes | the measure above the rows; tokens that begin with `\` and `'` |
| **O24** `\r\n`, both ends of an arrow, how much was cut | in part | both ends are in row 1. `\r` is shown as on the screen, and `…` says only that something is missing |

The challenger's alternatives: no colours, the fields of the CSS error and cutting the link are taken. Python's own `traceback` in place of Rich is not: it would change the look that T-0085 settled. A ticket of its own for the report is not proposed: the criterion is in this ticket, and the change is smaller now.

## Draft 2, before it was committed

A fresh agent in the same role, with a shell, 2026-12-29. It ran the prototype on the newest and the lowest packages and tried to beat it. Verdict: conditional; its five conditions are met. **No objection is set aside.** Two inputs are with the coordinating session only: they concern Rich itself.

| Objection | Accepted | What came of it |
|---|---|---|
| **P1** A report with a `SyntaxError` can still be slow on the lowest Rich | yes, reproduced | that line is cut at 500, the arrow with it |
| **P2** A tag of markup inside the token: taking the tag out put the whole token together | yes, reproduced | masked again after that; row 18 |
| **P3** Groups in each other take very long: 6.6 s for 24 | yes | all messages together 50,000; 40 groups take 0.13 s |
| **P4** An exception that refuses to be changed half-way lost its cause | yes | inside the `try`; row 15 |
| **P5** Another thread sees the link missing | yes | said in the docstring and under "Risks" |
| **P6** The name of a type is not masked | in part | named on the page. It is the program's own, as a file name is |
| **P7** A worker quotes a message once more, so a token with `\` or `'` is not found | yes | the page's advice for the token; reading 9 stands |
| **P8** Row 14 would not have seen P1 | yes | lengths are checked, and the lowest Rich runs once |
| **P9** A message of exactly 10,000 had a `…` | yes, reproduced | repaired; row 14 says what is expected |
| **P10** A CSS mistake that led to another exception showed the address of an object | yes, reproduced | every exception of the chain is looked at. Inside a group it is not, and the user's section says so |
| **P11** Notes lost their line breaks | yes | each note keeps them |
| **P12** Some odd exceptions are LEFT-OUT | in part | `SyntaxError()`, `SyntaxError(5)` and a line of `bytes` have a report now, row 19. The others are as today |
| **P13** Row 19 was no G row, and `on_mount` would fail first | yes | the case has no known token now, point 8 and row 11 |
| **P14** "At most 0.12 s" was written as a promise | yes | "Measured" names the shapes and says that it is no proof |
| **P15** A small limit for that line and one for the whole report | yes | both taken |
| **P16, P17** Lines of our own in place of Rich's wrapping; a higher lowest Rich | no need | P15 holds for the same inputs |
| The user's section: missing limits, words nobody explained, what happens without a yes | yes | rewritten |
