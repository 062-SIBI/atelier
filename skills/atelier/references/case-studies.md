# Case studies: what real runs taught us

Eight real runs, anonymised: no people, companies, products or private figures. Numbers are kept because they show how far each run was from the gate. Some runs predate the revision limits in `SKILL.md` and went well past them; they are here because of what that cost. Scores are the lowest other-family scorer (common / task where both were recorded).

## C1. UI redesign where one score was not blind
**Situation:** app screens looked machine-made; mockups only. Midway the user added "simple and readable".
**What happened:** the criteria meeting weighted that late constraint highest (30%). Three families built candidates, each scored blind by the other two: 8.35, 8.13, 8.75. The merge, built on the top candidate, was scored 9.25 / 8.98 with every item at least 8.5 and no blockers, but one scorer had seen earlier results before scoring, and a reference image was missing. Not yet tried on a device.
**Lesson:** a concrete, user-weighted rubric plus merging onto the strongest candidate gave the highest numbers of any run. They did not make a pass. A scorer who saw earlier results is no longer blind, so that score is void. That family still sent a score for this version, so it cannot be declared out for it; under the current rules the merge could pass only after that family gave a fresh blind score of the same version. Now that score is not entered in the score file at all: it stays in the run log, the family goes into `void_scores`, and the run fails until that family sends a fresh blind score; any blocking defect it raised goes into `open_defects` for the blind scorers to clear.

## C2. Puzzle game level: narrow fixes that never converged
**What happened:** the first candidate scored 6.25 with a blocker: it had changed tuning values outside the spec without approval. Plan-stage rounds went 7.10, 7.38, 7.48, 7.63, 7.56, 7.72, 7.20. Each rewrite of one rule brought new defects; 8 of 11 late defects were code edges a document cannot pin down. Work moved to code with tests. Six more rounds: one family scored 8.26–8.47 every time, the other 7.59–7.78, each fix exposing a new timing edge case. One edge-case survey found 36 cases, 11 blocking, from 7 root causes, so the design was rebuilt. Result: [unverified].
**Lesson:** this run went far past the revision limit. Under the current rules, when the one allowed fix fails, stop and report, and offer an edge-case survey and a redesign from the brief as the first option; a redesign is a new run that the user approves.

## C3. Designing the process itself
**What happened:** v1 passed at 8.30 / 8.05. Each later version added rules, and scores fell: 7.80 / 7.60, then 7.35 / 6.55. Across sixteen versions scores stayed between 6.5 and 8.1. The stop rule froze the best version and moved to a pilot on real work, which passed at 8.48 (one scorer). A smaller amendment passed at 8.29 / 8.09 once past scores were withheld from scorers; exactly the scored version shipped.
**Lesson:** each added rule is new attack surface; freeze and pilot rather than polish.

## C4. Bug fixes after a field test
**What happened:** after merging and one fix round, the lowest items were 7.2 (data kept) and 5.8 (a companion-device link). "No real-device test" counted as a blocker, so the gate could not be passed from the desk. Later rounds were reviewed by another family, but the final one-line fix only by its author's tests. The user then tried it on their device and accepted the build as a draft at their own risk; that was not a gate pass.
**Lesson:** when only a device or a human can verify something, keep it out of the AI gates and scores and put it on the separate "please try this" list that goes with the proposal. The final one-line fix still needed an other-family check.

## C5. Client report with missing facts
**What happened:** it scored 5.30 / 4.20. Roles were unclear, re-check evidence was missing, and there were blanks; filling blanks alone was estimated to reach about 6.4. The user had actually wanted a different deliverable redesigned (C1).
**Lesson:** scorers cannot grade facts they were never given, and the ask should be confirmed before round 1.

## C6. App logic feature with hidden checks
**What happened:** the chair kept 15 hidden edge-case tests. Results: 14/15, 14/15, 15/15 (the last over the size limit). Cross scores: 8.45, 7.45, 7.45. A scorer-reported defect in the top candidate was reproduced as a test and fixed in the merge: 8.60 / 8.48, 16/16 checks. One scorer may have recognised its own code.
**Lesson:** hidden tests and reproduced findings make scores trustworthy. Blinding is weaker for code.

## C7. Fallback plan for a translated meeting
**What happened:** after round 1 (three candidates: 9.7, 9.1 and 5.8), the user said they wanted a working setup, not a script. In round 2 both candidates fell below the gate (7.7, 6.4). The merge scored 8.3 with one blocker: an unchecked feature was stated as fact. The chair fixed it without re-scoring, which broke the method: a changed merge must go back through steps 3 and 6. Opening a real meeting settled the key unknown; a rehearsal found a problem nobody predicted.
**Lesson:** an unverified claim stated as fact is a blocker. A live check is the best way to settle an operational unknown before the next design round, but it never replaces re-scoring a changed merge.

## C8. This skill package
**What happened:** both candidates passed with one scorer each, but the merge fell below the gate. READMEs and the example contradicted SKILL.md on approvals, the gate script accepted missing or malformed input, and one README overstated the blinding. The one merged revision fixed all of those, and one scorer passed it, but the other found four new blockers: a rounding margin in the gate script, a missing scorer that looked like a legitimate fallback, an example that contradicted the sample file, and a blinding script that could overwrite its inputs. By the method, the run stopped there and a new run started. In the new run both scorers confirmed those four fixes, yet new blockers appeared in this very file (lessons that read as loosening the gate) and in the gate script (a repeated key in the scores file silently overwrote an earlier value). Two later review rounds kept finding the same kind of blocker: look-alike and invisible-character spellings of company names slipped past the gate script's name matching, a score that was not blind could still count, and the blinding script missed product names while rewriting evidence ("40%" next to a company name became a placeholder). Each patch to the matching lists invited the next spelling. Rounds 11 to 15 found the same pattern in the blinding script itself: each fix to how it copied, escaped or matched text opened a new way to miss a clue or print a misleading line, so 0.9.0 removed it and gave blinding to the chair's reading with a checklist.
**Lesson:** a merge can score below its parts. Every file and script is part of what gets scored, and safety scripts get attacked like code: test their edges (near-miss numbers, missing scorers, path collisions) before scoring. Read every lesson as a scorer would: a lesson that seems to excuse skipping a step will be read that way. When a script keeps failing on the same kind of judgement (is this spelling the same company?), stop patching it: give that judgement to the chair, make the script check only what it can check exactly, and say so in the docs.

## Patterns that should change how the method is run

1. **When the one allowed fix fails, stop and report.** Offer an edge-case survey and a redesign from the brief as the first option. Runs that went far past the revision limit kept circling below 8. (C2, C3)
2. **Score only what can be verified at this stage.** Code behaviour needs runnable tests; device and human-feel items go on the "please try this" list, outside the gates and scores. (C2, C4)
3. **Facts first.** Missing source facts cap accuracy; collect them instead of revising. (C5)
4. **Confirm the deliverable before round 1.** Two runs scored the wrong thing. (C5, C7)
5. **Every fix gets an other-family check, even one line, and a changed merge is scored again.** Fixes create new defects. (C2, C4, C7, C8)
6. **Merges need the full gate.** Cross-file contradictions appear at merge time. (C8, C6)
7. **Scripts must reject bad input, and claim only what they can check exactly.** A gate that accepts missing fields passes things silently; a script that guesses at names or rewrites text gives false comfort. (C8)
8. **Unapproved scope changes and unverified claims are blockers.** (C2, C7)
9. **Ship exactly what was scored, and withhold past scores.** (C3)
10. **Keep the lowest-scorer rule.** For six rounds one family scored 8.26 to 8.47 and another 7.59 to 7.78 (up to 0.88 apart); an average would have passed real defects. (C2)
