# T-0087: the challenger's objections to draft 1 of the test plan

`harness-challenger`, 2026-12-29, on draft 1 (not committed). Verdict: conditional, with eight conditions; it found the design and the order of the checks right, and no way for a token to go unencrypted to another computer without the flag. It ran nothing; what is marked "run" was run by the author afterwards (`probes/`). The conditions are met in draft 2. One objection, O9, is answered in part, by whom the records belong to.

| Objection | Accepted | Answer in draft 2 |
|---|---|---|
| O1: `127.0.0.1\@evil.test` with `bearer` gets LOGIN | yes | rows 1 and 8 |
| O2: the flag alone does not repair five of the crash cases | yes | the table: these five have no login in the URL |
| O3: what the tests of secrets lose was described wrongly; a control gets weaker | yes | the table and the paragraph below it: the steps before the check keep login and token together |
| O4: `test_the_report_does_not_depend_on_any_secret` passes on a refusal | yes | named, and it asserts the error that it means |
| O5: no row with the flag on for this computer and for `https` | yes | row 4, with a mutation |
| O6: R2-7 and the input of reading 5 have no row and no sentence | yes | row 16 and the texts |
| O7: C-02 of T-0086's stage 7 (`ws://localhost`) is not listed | yes | row 5, with a listener on `[::1]` |
| O8: a new shared file would not start the job on Windows | yes | no new file: N imports from `test_which_server.py`; the workflow stays |
| O9: row 21 has records of another ticket | in part | the row has the test only. The two records (the times of TR-06 in T-0086's ticket, and that its test fails on the old code on Windows) were given to this branch by the coordinating session; they are no row of the plan, and that session says where they go. Three points, not four |
| O10: `failing.txt` belongs to another prototype | yes, run | run again with the prototype that is in `probes/` |
| O11: "one parsed URL" is not literally so | yes | point 2: the same text, the same parser |
| O12: kinds and mutations of rows 2, 9, 14, 15, 17, 19, 20 | yes | done |
| O13: sentences of the page that become wrong | yes | listed in the texts |
| O14: what a teacher or a student could misunderstand | yes | the texts: who may use the flag, first look whether `https://` was meant, LOGIN for somebody who cannot change the server, causes that one does not see |
| O15: claims without a record; the lowest packages | yes, run | `urls.txt`, `harness.txt`; the new file runs once with Python 3.10 |
| O16: more hosts | yes, run | rows 1 and 4 |
| A: look once more when a request is sent | no | "What stays open": the spec holds one check for enough |
| B: import the helpers | yes, taken | as O8 |
| C: one step in place of three | no | three steps give each text its place in the order, which row 11 tests. What only the constructor needs is not kept on the client |
| D: SCHEME for `http:/host` | not here | beyond the spec: named to the user under "What stays open" |
