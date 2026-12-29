# 複查（2026-12-26）

兩個沒有參與投票的 agent（claude-opus-5-6）對照原文檢查 README.md 的第一稿。以下是原文；README 之後依此修改。行號指第一稿。

## votes

All paths are relative to the report folder.

**Votes:** all eight JSON blocks were parsed and compared with the prose and tables. They agree everywhere, and the README.md:9-16 table is correct. The only changed vote is Gemini Q1, C to D (round-1/gemini.md:38, round-2/gemini.md:23). The Q8 split of 3 to 1 is correct, and name_version_in_command is true in all eight.

**Hashes:** all 10 hashes in the two sha256 files match the files.

**Prompts:** prompts/round-1.md is head + assessment + facts verbatim. prompts/round-2.md holds the four round-1 answers in the order given in labels.txt; only their heading levels differ.

**Numbers that hold:**
- 135 facts
- 3.15 suite: 2060+1311+1459 = 4830 passed, 3+0+1 = 4 skipped
- 3.13.18 warning in 2 of 6 runs; 3.15.3 in 0 of 3
- one more pass than on 3.14 (4830 against 4829)
- 3.11 ends 2027-10
- the member, model and CLI versions that calls.txt covers (GPT and Gemini only)

**Other sentences:** I checked every README sentence that attributes something to a member or to "the four". Q2, Q3, Q5 and Q7, the author's position and the GPT/Gemini run details hold, apart from the findings.

**Not checkable from the folder:** the Fable and Opus model/effort settings, the empty folders, and the agy 1.2.10 starting version. Only the folder was read; nothing was written.

### high: The conditions are headed "the intersection of the four", but items 3, 4 and 5 are closer to a union

README.md:37 says 「四位的交集，依重要性」. Several parts were not asked for by all four in their conditions.
- Item 3 (README.md:41), `all` also handled and a real import: Opus (round-2/opus.md:37) and GPT (round-2/gpt.md:73) ask for both. Fable's condition names only `runtime` (round-2/fable.md:98). Gemini's asks only for clean `pip` and `uv pip check`, with no import and no `all` (round-2/gemini.md:58).
- Item 4 (README.md:42), one local-model run each on Windows and Apple Silicon: this is Opus's wording (round-2/opus.md:38). Fable asks only for MLX on macOS (round-2/fable.md:101). GPT says 「適用硬體」 without naming Windows (round-2/gpt.md:71). Gemini's Colab condition does not name 4-bit Gemma (round-2/gemini.md:57).
- Item 5 (README.md:43), `encoding="utf-8"`: not in GPT's conditions, which ask to test Chinese file I/O on Windows and to document macOS limits (round-2/gpt.md:69,75).
- The order is not shared either: GPT and Gemini put the teaching run before `outlines` (round-2/gpt.md:71-73, round-2/gemini.md:57-58); Opus and Fable put it after (round-2/opus.md:37-38, round-2/fable.md:98-99).

Fix: Call the list a summary compiled by the coordinator, and mark each part with who asked for it (4/4, 3/4 and so on). Or cut it down to what all four really asked for. Say that the order is the coordinator's.

### high: The asyncio retest was a condition of all four; it came back positive, but the README does not turn that into an open condition

All four put the T7 retest on a newer 3.13 in their conditions: round-2/opus.md:36, round-2/fable.md:97, round-2/gpt.md:69, round-2/gemini.md:59. Fable adds that if the warning is still there, the cause must be found before async core work starts (round-2/fable.md:97). In round 1 Fable also said that a real defect behind T7 would change its Q4 vote to 3.12 (round-1/fable.md:83). README.md:47 reports the warning in 2 of 6 runs on 3.13.18 with 「原因未查」, but the condition list (README.md:39-43) contains neither the retest nor the follow-up. README.md:35 still says only that the committee wants a retest and that the warning is not enough to change the choice. That judgement was made before the positive result was known.

Fix: Add a condition: find the cause of the warning before the async-core work of epic 0003 starts. In the Q4 paragraph, say that the retest was done after the vote, that the warning persists on 3.13.18, and that no member has seen this result.

### medium: The Q6 recommendation leaves out the version floor that two members call necessary

README.md:14 and README.md:41 recommend moving `outlines` to its own extra and testing installs. Opus says moving it is not enough: the new extra must limit the Python version or set a recent lower bound, or pip still falls back to the broken old release (round-2/opus.md:29). Fable says the new extra must have a lower bound so that unsupported Pythons fail clearly (round-2/fable.md:76). Fable's confidence here is only 0.60, and it wants the change to ship with v0.8.0 and its migration notes (round-2/fable.md:73,77). As written, the README's fix would only move the silent fallback into the new extra.

Fix: Add to Q6 or condition 3: the new extra needs a lower bound on `outlines` (or a Python limit) so that it fails instead of falling back. Mention Fable's timing point.

### medium: The security-audit (pip-audit) condition, raised by three of the four, is missing

Fable: pip-audit must cover at least the recommended version (round-2/fable.md:96). GPT: the audit must cover the minimum, the recommended version and combinations that resolve differently (round-2/gpt.md:73). Gemini: consider covering the minimum and the recommended version (round-2/gemini.md:58). Opus also notes that 3.13 and 3.14 have never been audited (round-2/opus.md:49). README.md:39-43 never mentions auditing, so the user would recommend 3.13 without learning that only 3.12 is audited (facts.md:311, C27).

Fix: Add a condition or a "three of four" item: extend pip-audit to 3.13, or accept the gap explicitly. Name the upkeep cost in C28 (facts.md:313).

### medium: The Q8 amendments are credited to all three supporters, but no single supporter asked for that set

README.md:33 says 「贊成的三位也要求修改條文」 and lists three changes: "at the latest" wording, CI plus one Colab run before following Colab, and avoiding mid-term.
- Fable asks for "at the latest" and CI plus one Colab run, and says nothing about terms (round-2/fable.md:88-89).
- Opus asks for the option of earlier removal, and for CI coverage and avoiding mid-term, but not a Colab run (round-2/opus.md:31).
- Gemini asks for CI and teaching tests before following Colab. Its mid-term exception is about the removal rule, not the Colab rule, and it does not ask for "at the latest" (round-2/gemini.md:70).

Fix: Say that all three want the text changed, then list each change with its author, or say "taken together".

### low: GPT's Q8 objection is given a mid-term argument it did not make

README.md:33 says GPT objects that a fixed rule may force a course to change environment 「在學期中」. GPT wrote that it may force courses to change soon after upstream support ends (「在上游終止支援後不久」, round-2/gpt.md:61). The mid-term point comes from Opus and Gemini (round-2/opus.md:31, round-2/gemini.md:70).

Fix: Replace with GPT's own reason: soon after upstream end of support.

### medium: Gemini's change of vote is said to meet exactly the condition it wrote in round 1, which is only partly true

README.md:18 says Gemini changed after the 3.15 test passed and 「這正是它第 1 輪寫下的改票條件」. The round-1 condition was wheel resolution on three platforms, a full test run, and no dependency obstacle (round-1/gemini.md:42). An obstacle remained: `runtime` falls back to `outlines 0.0.41` on 3.15 (assessment-v2-changes.md:23), as Gemini itself notes (round-2/gemini.md:17). The full test ran only on macOS arm64 (assessment-v2-changes.md:19,24). Gemini also gives a second reason: option D was reworded between rounds to say that 3.15 does not block merging and must pass checks on three platforms first (round-2/gemini.md:5,25; assessment-v2-changes.md:33). The README does not say that the option changed.

Fix: Write that the condition was largely met, and name the reworded option D as the second reason. State that D's text changed between the rounds.

### low: The Q1 row omits the gate for declaring 3.15 supported and the hole members found in it

README.md:9 says only that 3.15 does not block merging at first. The option voted on also requires green Linux CI and passing Windows and macOS install tests before support is declared (assessment-v2-changes.md:33). Opus and Fable warn that this gate would not catch the `outlines` problem, and that D sets no declaration conditions for 3.13 and 3.14 (round-2/opus.md:43, round-2/fable.md:114-116).

Fix: State the declaration gate in the result, and add that 3.13 and 3.14 need the same gate plus a `runtime` import check.

### low: Starting CI now changes the confirmed scope of epic 0003, and the README does not say so

README.md:13 recommends a separate ticket now, and README.md:39 lists what the user must decide without this. The CI extension to 3.13, 3.14 and Windows is already in epic 0003's confirmed requirement (facts.md:315, C29). Fable says moving it out needs the user's agreement (round-2/fable.md:93). Opus says the epic's scope must be changed at the same time to avoid duplicate work, with full Windows tests staying in the epic (round-2/opus.md:28).

Fix: Add to condition 1 that the user also approves moving the CI extension out of epic 0003, and say that full Windows tests stay there.

### low: No confidence values are shown, so weak and strong agreement look the same

The README.md:7-16 table shows letters only. Round-2 confidence ranges from 0.60 (Fable, Q6) and 0.65 (Fable, Q8) to 0.96 (GPT, Q1 and Q5): round-2/fable.md:123, round-2/gpt.md:94-101. Q2, which the README itself calls not technically necessary (README.md:34), got 0.74 to 0.82 (round-2/opus.md:52, round-2/gemini.md:73).

Fix: Add the range of confidence for each question to the table.

### low: Other wording problems are accepted as true in one sentence without naming them

README.md:52 says the members' other wording points are 「屬實」 and leaves the assessment unchanged, but does not list them. A reader cannot tell which statements of the assessment to distrust without reading four closing sections (round-2/opus.md:41-49, round-2/fable.md:105-120, round-2/gpt.md:77-90, round-2/gemini.md:63-70). Some affect decisions, for example that no warning on 3.12 and 3.14 is not proof of a fix (round-2/opus.md:47), and that "supported" is not defined for extras and models (round-2/gpt.md:90).

Fix: List the few points that matter for the decision with their source lines, and say who checked them.

### low: Some statements about how the run was done have no evidence in the folder, and the post-vote checks are not marked as unreviewed

- evidence/calls.txt:1-16 records only the agy and codex calls. Nothing there supports the Fable and Opus model and effort settings (README.md:24-25), the empty folders (README.md:26-27) or the agy update from 1.2.10 (README.md:64).
- README.md:65 says N1 to N4 had no second check before the vote, but does not say the same of the follow-up results in README.md:47-51. For the `outlines`, `dspy` and CI-set results the evidence is a one-line summary without command output (evidence/runs-3.15-and-3.13.18.txt:17-19).

Fix: Mark these statements as the coordinator's own account, or add the records. Extend the limitation in line 65 to the follow-up checks.

### low: The claim that neither Claude answer used anything outside the prompt is too strong

README.md:63 says the Fable and Opus answers cite nothing beyond the prompt. Fable's round-1 answer states that it checked several facts from memory, including PEP 649, PEP 686 and pip's fallback behaviour (round-1/fable.md:3). The round-1 prompt allowed this if marked (prompts/round-1-head.md:3), so it is not a breach, but the sentence is inaccurate.

Fix: Say that no project information from outside the prompt was found, and that Fable marked some general Python knowledge as from memory.

## fairness

I read README.md, assessment.md, assessment-v2-changes.md, author-position.md, all eight answers, both prompt heads and every file in evidence/. In facts.md I read only the entries behind the disputed points. Of the two full prompts I checked only the fingerprints, not the text.

These parts hold up:
- The vote table matches all eight JSON blocks.
- The current files match every recorded SHA-256 fingerprint, including author-position.md.
- The post-vote claims at README.md:47-50 match evidence/runs-3.15-and-3.13.18.txt.
- The round 2 prompt tells members not to agree just because others do (prompts/round-2-head.md:6), and I found no push in it.

The main faults are in README.md: the asyncio condition, the audit gap, the undefined meaning of "supported", and limits that understate how dependent the four votes are.

### high: The asyncio retest was a condition of all four members; it came back positive, but README.md does not connect this to Q4

README.md:35 says the committee wants the 3.13 asyncio warning retested and that it does not justify another choice. README.md:47 reports that the retest was done and the warning still appears on 3.13.18 (2 of 6 runs), cause not investigated. The two lines are not linked, and the condition list (README.md:39-43) does not mention the warning. All four members listed the retest as a condition: round-2/opus.md:36, round-2/fable.md:97, round-2/gpt.md:69, round-2/gemini.md:59. Fable said what follows if the warning persists: the cause must be found before work on async core starts (round-2/fable.md:97). Fable would also move to 3.12 if the warning proves to be a real defect (round-1/fable.md:83). README.md also leaves out why this matters: 3.13 no longer gets ordinary bug fixes, so upstream may not repair it (round-2/opus.md:17, round-2/fable.md:31).

Fix: In README.md:35, say that the retest was done after the vote and the warning persists on 3.13.18, that the members voted without knowing this, and that 3.13 receives security fixes only. Add a condition: find the cause before epic 0003 implementation starts, and reconsider 3.12 for Q4 if it is a real defect.

### high: The security-audit gap for the recommended version is missing

Three members made pip-audit coverage a condition: round-2/fable.md:96 (at least the recommended version), round-2/gpt.md:73 (minimum, recommended and differing sets) and round-2/gemini.md:58 (evaluate covering minimum and recommended). The fourth notes that 3.13 and 3.14 have never been audited (round-2/opus.md:49). GPT rated the gap high in round 1 (round-1/gpt.md:85-91). README.md never mentions pip-audit or an audit, although it recommends that students install 3.13 (README.md:12).

Fix: Add a condition that pip-audit covers at least the recommended version, attributed to three of four members. State that today it runs only on 3.12.

### high: GPT's high-severity objection that 'supported' is undefined is not shown

round-1/gpt.md:9-23 (H1) says Q1 never defines what formal support covers, and that if it means every extra works, even 3.12 lacks enough evidence. GPT repeats this in round 2 as still open (round-2/gpt.md:90). Opus and Fable add that option D gives no declaration conditions for 3.13 and 3.14, and that its 3.15 gate would let the broken outlines combination pass (round-2/opus.md:43, round-2/fable.md:114-116). README.md:9 presents Q1 as a clean 4-0. README.md:52 refers to the remaining points only as 'other wording problems', but these are gaps in substance.

Fix: Add a Q1 entry to the objections section: 'supported' has no defined scope (core and CLI, extras, running a model), and 3.13 and 3.14 have no declaration criteria. Ask the user to settle the scope before classifiers change. Stop calling these points wording problems.

### medium: Limits do not say that all votes rest on one fact base the members could not check

README.md:61 gives only overlapping training data as the reason why four equal votes are not four independent proofs. The stronger reason is in the prompts: members had to use only the supplied message, with no tools, files or web (prompts/round-1-head.md:3, prompts/round-2-head.md:3). Fable wrote that it could not check the dates and versions from memory and took the facts as given (round-1/fable.md:3). The committee therefore tested the reasoning, not the facts. Also, the author and one member are the same model, Opus 5.6. README.md:25 and README.md:56 show this separately, but the limits do not name it as a dependency.

Fix: Add to the limits: all members judged the same facts.md and assessment supplied by the coordinating session and could not verify them, so unanimity shows consistent reasoning from one source. Also say that one member is the same model as the author.

### medium: The conditions are called the intersection of all four, but several parts are not

README.md:37 says '四位的交集'. A local model run on both Windows and Apple Silicon (README.md:42) is not in Fable's conditions, which ask only for Colab and MLX on macOS (round-2/fable.md:99-102); GPT says 'suitable hardware' (round-2/gpt.md:71). Handling `all` (README.md:41) is a condition only for Opus and GPT (round-2/opus.md:37, round-2/gpt.md:73). An actual import check is not in Gemini's condition (round-2/gemini.md:58). Meanwhile the asyncio retest, which really is common to all four, is left out.

Fix: Call the list a merged summary by the coordinating session, and mark for each part how many members asked for it. Add the items that were common but dropped.

### medium: Q3 has no counter-argument, and the known weaknesses on 3.10 are never mentioned

The section on the strongest objections (README.md:31-35) covers Q8, Q2 and Q4 only. For Q3, members named real objections: waiting for v0.8.0 prolongs exposure to known weaknesses on 3.10 (round-2/opus.md:13, round-2/gpt.md:9), and school terms and classroom updates were not counted (round-2/gemini.md:12). GPT asks for the risk to be announced immediately (round-2/gpt.md:9) and for the affected extras to be documented for the transition (round-2/gpt.md:75). README.md does not tell the user that some extras on 3.10 install packages with known weaknesses (assessment-v2-changes.md:14).

Fix: Add a Q3 entry: v0.8.0 leaves 3.10 users of the runtime, all, huggingface, memory and mlx extras exposed until then. GPT asks for an immediate notice. The timing also has to fit the school term.

### medium: The Q3 question carried its own answer, and the members' correction was not adopted

assessment.md:67 states as fact that the cheapest time is before the epic 0003 spec and that changing 0.7.2 would reopen finished acceptance. Option B then repeats that timing (assessment.md:89). The source, C32, is marked inferred in facts.md. Opus and GPT both objected that it was not labelled as an inference and left out school costs (round-1/opus.md:56, round-1/gpt.md:118). assessment-v2-changes.md:3 says it lists the adopted corrections, but it neither includes this one nor says which points were left out. All four then gave this reason for B. README.md:58 admits only in general that the framing may have influenced members.

Fix: In the limits, say that the Q3 options and text favoured B, that the 'cheapest time' claim is an inference, and that this objection was not carried into version 2. Treat the 4-0 on Q3 as weak evidence.

### medium: Gemini's changed vote is explained too neatly

README.md:18 says Gemini moved to D after the 3.15 tests passed and that this was exactly its stated condition. The condition was wheel resolution on three platforms, full tests and no dependency obstacles (round-1/gemini.md:42). N3 shows an obstacle, the old outlines in `runtime`, and the full tests ran only on macOS arm64 (assessment-v2-changes.md:22-24). Option D was also rewritten between the rounds to make 3.15 non-blocking (assessment-v2-changes.md:33), and Gemini names that rewrite as a reason (round-2/gemini.md:5, :25). README.md does not mention that the option changed.

Fix: Say that the condition was met only in part, and that the wording of D was changed between the rounds, which Gemini also gave as a reason.

### medium: Q5 to Q8 had one vote only, and Q8 bundled three rules that conflict with Q2

README.md:18 says round 1 had only Q1 to Q4, but does not draw the consequence: Q5 to Q8 were voted once, on new options no member had reviewed beforehand. Fable objected that Q8 A ties three rules into one vote and that the first conflicts with the Q2 result (round-2/fable.md:118), and that Q7 assumes the minimum will rise (round-2/fable.md:120). README.md:33 omits the bundling objection. It also gives all the amendments to 'the three in favour', although they differ: only Fable asks for '最遲' (round-2/fable.md:88), and avoiding mid-term changes comes from Opus and Gemini (round-2/opus.md:31, round-2/gemini.md:70), not Fable.

Fix: State that Q5 to Q8 were voted once without prior review, that Q8 bundled three rules, and that no member accepted its text unchanged. Attribute each amendment to its author and offer the user the three rules as separate decisions.

### medium: Important reservations on Q5 and Q6 are missing, and confidence is not shown

Q6: README.md:14 shows a plain 4-0. Fable gave it 0.60, called option B an acceptable second choice, and said the change alters `runtime` and belongs in the v0.8.0 migration guide (round-2/fable.md:73-77). Opus and Fable both say moving outlines is not enough: the new extra needs a version limit or floor, or pip still falls back to the broken release (round-2/opus.md:29, round-2/fable.md:76). Q5: moving CI work out of epic 0003 changes a requirement the user already confirmed and needs their consent (round-2/fable.md:93; Opus also wants the epic's scope changed, round-2/opus.md:28). README.md:13 does not say so.

Fix: Add the confidence range per question. For Q6, add the version floor and the v0.8.0 timing. For Q5, tell the user that it changes the confirmed scope of epic 0003.

### low: Post-vote checks and the runs of the two Claude members are not marked as less well documented

README.md:65 says N1 to N4 had no second check, but the later checks at README.md:45-51 carry no such note, and nothing in the folder shows that anyone else verified them. README.md:69 lists call records in evidence/, but evidence/calls.txt covers only agy and codex. There is no record for Fable or Opus, so their model and effort settings (README.md:24-25) cannot be confirmed from this folder.

Fix: Extend README.md:65 to the post-vote checks, and say that the call log covers only GPT and Gemini.
