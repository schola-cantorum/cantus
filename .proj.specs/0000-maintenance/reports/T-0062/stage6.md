# T-0062: stage-6 review

Two fresh `harness-reviewer` runs, Spec and Standards, on commit `6e820ea` against `main` `d89843b`, without a `model` argument (model, effort and version are in the last line). The
checkout did not change while they read. No high-severity finding.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F1 | "Four forms tried in Chromium" overstates: two of them are fast for the parser whoever sends them | med | fixed: measured (`timings.txt`), the entry says few forms were tried and gives no guarantee |
| F2 | It does not say the timing is on one machine, nor that 60,000 is not a limit | med | fixed, entry and research |
| F3, S-7 | Unmeasured items missing from the entry | med | fixed: one line lists them, except the tunnel, which the entry names above, and the chunk header, left out for the reason in the ticket |
| F4 | "A fix is public" is not in the research, and sounds more settled than an unreviewed pull request | low | fixed, both |
| F5, S-5 | Which parser is used: say it by what is installed; Colab's recorded environment has httptools | low | fixed, both; Colab is in the research as an inference |
| F6, S-6 | The title suggests that an older h11 is safe | low | fixed |
| F7, S-14 | The one visible sign, uvicorn's log line, is not named; "stops" can be read as an exit | low | fixed |
| F8 | "keeps it stopped" in the ticket was not measured | low | fixed |
| F9, S-2 | The test plan table had a shifted row, no P row and two columns missing | med | fixed |
| F10, S-15 (last) | `serve.md` does not say that auth does not stop this | low | reported, then added to this ticket by the coordinating session's decision: a paragraph on the serve page and its mirror |
| S-1 | No coverage report | med | fixed |
| S-3 | "Revisit when" sits in a ticket nobody reads at the next release | med | the ticket names who carries it; an `OPEN-QUESTIONS.md` entry was not added, because T-0059 is editing that file |
| S-4 | No usable advice for readers who follow the tunnel pages | med | fixed: treat it as possible, close the tunnel after use, and no setting was found |
| S-8 | No raw output kept | low | fixed: `timings.txt`, and how to repeat it; the script stays out, with the reason |
| S-9, S-10 | T-0059 and the stage-4 gate cannot be followed from the ticket | low | fixed |
| S-11 | `(*local*)` undefined | low | fixed |
| S-12, S-13 | 「畸形」, 「伺服器」 against the neighbours' words | low | fixed |
| S-15 | No pull request link; the skill's use not recorded | low | the skill is recorded; no link, like the three entries on `cantus tui` above it |

Fixed in `60ee2dd`. Both transcripts: `claude-opus-5-6`, effort `high`, Claude Code 2.1.354.

## Delta review of `60ee2dd`

One fresh `harness-reviewer`, Spec axis, on the fix alone (`claude-opus-5-6`, `high`, 2.1.354): 0 high, 0 medium, 9 low, all fixed in the commit that adds this section. Two change the
shipped entry, one phrase each: which parsers must both be absent (D3), and that it is `cantus serve` that has no setting (D1). D2 and D4 to D9 are in these records. The two phrases were read
in the next round.

## Delta review of `24aadfb`: the serve page, and the two phrases above

One fresh `harness-reviewer`, Spec axis: 0 high, 3 medium, 9 low. The two phrases are right. All findings on the page are fixed in the commit that adds this section: it says that installing
`httptools` or `zttp` was not tested (E1), what a reader can do (E2), that auth stays on (E6), who can send the request, in a paragraph of its own (E7), "before cantus checks anything" (E8),
a duration like the entry's (E9), the sentence of the TUI page for the link (E10) and two words (E11). In the records: AC 5 in both tables and the stage-8 record of the page (E3), the
page in "Revisit when" (E4), this file (E5), the Chinese summary (E12).

## Delta review of `63f00e0`: the final wording

One fresh `harness-reviewer`, Spec axis: 0 high, 1 medium, 6 low. The medium: the ticket had no stage-8 record of the serve page although the section above said so; added. The low ones on the
page (which install meets the problem, that repeating makes it longer, "stall the whole server", one Chinese verb) are fixed with the sentences the reviewer proposed, so no further round was
run. The other two are in the ticket and in this section.

The transcripts of both stage-6 axes and of all three delta reviews say `claude-opus-5-6`, effort `high`, Claude Code 2.1.354.
