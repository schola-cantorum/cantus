# T-0086: the challenger's objections to draft 1 of the test plan

`harness-challenger`, 2026-12-29, on draft 1 (not committed). Verdict: conditional, with eight conditions; it found the design and the departure from the epic's prototype right. It ran nothing; what is marked "run" was run by the author afterwards (`probes/`). All conditions are met in draft 2, none is set aside.

| Objection | Accepted | Answer in draft 2 |
|---|---|---|
| G1: no evidence that the user accepted reading 1 | the record is there | `ticket-rules.md`, section 1, came to `main` with T-0085 after the challenger had read it; quoted in the plan, the ticket corrected |
| G2: the red run on Windows lacks TR-08 and is not on `2580608` | yes | "Windows": rows 1, 5, 7, 8 on `2580608`, on a branch that is thrown away |
| G3: "without the `serve` extra" has no row | yes | row 20; `cantus.serve` is imported in one test only |
| G4: costs on Windows are not named | yes, run | "Measured", the texts, the contract list |
| G5: row 24 belongs to #148 | no | #148 was closed for changes and is merged; the coordinating session gave the finding to this branch |
| A1: a refusal on Windows was never measured, and the planned run would not show it; short timeouts | yes, run | 2.0 s, `ConnectionRefusedError`; the timeouts of W; a sentence on the page |
| A2: `[::1]` on the runners | yes, run | there on all three systems |
| A3: a draft pull request before the product breaks the order of the gates | yes | no pull request; the slices stay red, then green |
| R1: the mutation of row 19 changes nothing | yes | two others |
| R2: row 10 is G; nothing can be seen after `aclose()` | yes | done |
| R3: row 13 passes when a failure at B sets the flag | yes | A refuses again and B has to get the request |
| R4: row 14 may time out on Windows | yes | `timeout` 10 s |
| R5: an exception that is no `OSError`; a flag that is set too late | yes, run: true | point 4: one place, whatever the type, before anything else is done with the connection; row 7 |
| R6: the helper cannot make the certificate | yes | row 15 |
| R7: brackets and capitals in row 19 | yes | both rules get the parsed host |
| R8: where the connect call is replaced | yes | "How W makes things happen" |
| R9: the fragment | yes | row 16 |
| R10: ports that somebody else takes | yes | bound and not listening |
| R11: with `https` the head can go to `[::1]` after `127.0.0.1` was reached | yes, run: true | **the design changed:** point 5, every sending looks; row 11 has the case |
| R12: a cancellation that is handled after the deadline | yes, run: true | point 4; row 10 |
| R13a: tests that pass and show nothing | yes | listed; every moved test asserts that the proxy was reached |
| R13b: `http://server.invalid` with a token breaks again in T-0087 | yes | `https` |
| R13c: "the assertions stay" is not exact | yes | "but for the name" |
| R14: a URL without a scheme gets another text | yes | point 2: `http` and `https` only; row 21 |
| R15: the advice for `curl` points to a paragraph that changes | yes | row 22, and a sentence of its own in the texts |
| R16: claims without evidence | yes | `orders.txt`, `failing.txt`, `runners.txt`; what was not run is said |
| Alt 1: decide where httpcore tells how the attempt ended | yes, taken | point 4 |
| Alt 2: a network backend of our own | no | `httpx` does not pass one on; it would need a transport of our own |
| Alt 3: `localhost` is `127.0.0.1` only | no | against D2 and the text that the user approved; named under "Risks" |
| Alt 4: the red run on a branch that is thrown away | yes, taken | "Windows" |
