# Scorecard

## Common items (always used)

| Item | Weight | 10 | 8 | 6 or less |
|---|:-:|---|---|---|
| Goal and requirements | 25% | Exceeds the goal; every must-have plus a clear win | Every must-have met; the main user task completes | A must-have is weak or the main task stalls |
| Accuracy and verification | 25% | Every key claim checked, sources primary | Key behaviour and claims checked by test, source or calculation | Important claims unchecked or wrong |
| Feasibility and upkeep | 20% | Runs today with zero setup | The user can run and keep it alone with current tools | Needs new paid tools, skills or people |
| Usability and clarity | 15% | Reader acts in seconds | Reader can act or decide without extra explanation | Reader needs a walkthrough |
| Risk and cost | 15% | Risks named and contained, cheap | Security, legal, reversibility, time and usage reasonable | Unbounded risk or cost |

Weighted score = sum of (item score × weight) / 100. Compute the common and task totals separately. Compare unrounded values against 8.0; show two decimals only in reports.

## Task items

Step 0 adds 1-3 task items with weights summing to 100. They are required for L, scored on the same 0-10 scale, and give the separate task total.

## Instant fail

- Build or test failure (code)
- A security or privacy defect
- A missing must-have

## Blocking defect

An instant-fail reason, or anything that, unfixed, leaves a must-have unmet or stops the process. Each blocking defect must come with **the sentence or the test that would fix it**. A complaint without a fix is a note, not a blocking defect: before writing the score file, the chair moves such complaints to the notes, because the script counts every entry left in `blocking_defects`.

## Scorer output (use exactly this shape)

```
candidate: A
gates: {g1: pass, g2: pass}       # every gate from the final rubric
scores: {goal: 8, accuracy: 7.5, feasibility: 8, usability: 9, risk: 8}
task_scores: {item-name: 8}        # required for L
weighted: 8.02
task_weighted: 8.00
open_defects_checked: {od1: fixed}  # only when the packet listed open defects
blocking_defects:
  - defect: <what breaks>
    fix: <sentence or test>
strength: <one line>
biggest_failure_risk: <one line>
unverified: <anything you could not check>
refutations: "od2: <reason>"   # only for open defects marked refuted; run log only
```

## Rules for scorers

- Score only what is in front of you. Do not guess who made it.
- Do not see earlier scores or other scorers' notes before you score.
- Use half points if needed. Do not inflate to reach 8.
- Flag anything you could not check as unverified instead of assuming it works.

## Checking a run with gate.py

`scripts/gate.py scores.json` applies the pass rule (exit 0 pass, 1 fail, 2 bad input). Build the file from the scorers' raw outputs, which stay in the run log, for exactly one version. See `examples/sample-scores.json` in the repository root (not inside the skill folder); the fields below are the full format.

### What the script checks, and what you check

| gate.py checks | You check and record in the run log |
|---|---|
| Arithmetic: exact weighted totals with no rounding (7.9999 is below 8), every gate `pass`, common and task totals >= 8.0 on the lowest scorer, every item >= 7, zero blocking defects | Which company trained each model. **The script cannot tell two names for one company apart**: it accepts a listed id exactly, or `other-<slug>` with your note, and judges no spelling |
| Structure: required fields, no unknown or repeated field, numbers in range, one version per file, plain names | Whether each entered score was blind |
| Roster as written: one maker, every scorer family has a counted blind score, every `out` family has an allowed cause and a check note, every open defect was checked by a counted scorer | Whether each out note and company note is true: the script refuses a note that is empty, hidden, more than one line, longer than 300 characters or shorter than three letters or digits, but cannot read what it says |
| | Whether a family left off the roster really cannot do the job or be run with write isolation (its reason is in the run log's step 0 table) |
| | Whether the file copies every scorer output faithfully and leaves none out |

Every name (candidate, gate, task item, family id, open defect id) is 1-40 characters of `a-z`, `0-9` and `-`, starting with a letter or digit. Nothing else is accepted, so invisible, combining, full-width and look-alike characters cannot get into a name. Name gates and task items this way at step 0 (for example `within-scope`, `brand-fit`) so the rubric and the file use the same names. Names are lowercase only: a blind label such as `A` in a scorer's output is written as candidate `a` in the scores file.

### The file

- `"tier": "L"`, `"candidate"` (the one version this file gates, for example `merge-v2`; every scorer entry repeats it), `required_gates`, the five common `weights` unchanged, and `task_weights` (1-3 items summing to 100).
- `roster`: every family of the step 0 inventory for this version that has a model able to read and score this kind of item, once each, as `{"family": "<id>", "role": "maker" | "scorer" | "out"}`. A family with no such model, or one that cannot be run with write isolation (SKILL.md section 1), is left off the roster, with that reason written in the run log's step 0 table; it is not marked `out`.
  - `family` is the company that trained the model, written as one of the listed ids exactly: `anthropic`, `openai`, `google`, `xai`, `meta`, `mistral`, `deepseek`, `alibaba`, `moonshot`, `zhipu`, `microsoft`, `amazon`, `cohere`, `baidu`, `bytedance`, `tencent`, `nvidia`, `perplexity`. A model served through another company's app (for example an assistant that runs another lab's model) belongs to the lab that trained it. Any other company is `other-<slug>` (for example `other-reka`) with `"company_check": "<one line: how you checked who trained it>"`. A listed id may carry a `company_check` note too (step 0 records one for every family); the script prints it and judges nothing in it. Bare product names (`claude`, `gpt`, `gemini`...) are refused because they are neither a listed id nor `other-<slug>`, and `other-` followed by a listed company id is refused too. The script does not catch a product name behind the prefix, such as `other-claude`: it reads that as a new company, and the chair's roster check catches it. Two ids for one company would count as two families, and the script cannot see that: your roster check prevents it.
  - `maker`: exactly one, the family that made what is gated (for a merge, the family that merged it). Its own score is a self-score: discard it and never enter it.
  - `scorer`: every other family that is not out. Each must have a counted blind score, or the run fails.
  - `out`: a family that sent nothing for this version, with `"cause"` `"quota"`, `"subscription-ended"` or `"connection-failed"` and `"checked": "<what you saw>"` (the limit message, the plan page, the second error after one retry). Any other `cause` value is refused, because for any other reason (not invited, a low score) that family must score. The script cannot judge whether the `checked` note (or a `company_check` note) is true: `"cause": "quota"` with a note that says "not invited" still passes. Whether each note is true is the chair's check. Write it only after doing the check, and quote what you saw to the user. When exactly one scorer is left, the result is labelled single-family scoring; with none, the run fails and the result can only be a reference draft.
- `scorers`: one entry per scorer family with `family`, `candidate`, `"blind": true`, `gates` (each required gate `"pass"` or `"fail"`; in a counted entry, a gate missing from the entry fails the run (a first entry replaced by a rescore is not counted); a gate that is not in the rubric is refused), `scores`, `task_scores` and `blocking_defects` (`[]` when none; each is a non-empty text or `{"defect": "...", "fix": "..."}`). Optional: `open_defects_checked`, and the scorer's own `weighted` / `task_weighted` (the script recomputes them and notes a difference larger than 0.01), `strength`, `biggest_failure_risk`, `unverified` (each text, or a list of text lines).

### Scores that do not count, and open defects

- **A score that was not blind is not entered at all.** Keep it in the run log, add its family to `"void_scores"`, and get a fresh blind score of the same version from that family. A family in `void_scores` sent a score for this version, so it cannot be `out`; until its blind score is in the file, the run fails. That blind score must be made after the void one, in a fresh session; the script cannot see the order, so check the times in the run log. An entry whose `blind` is anything but `true` is refused with this instruction.
- **Open defects**: a blocking defect raised outside the counted scores goes into `"open_defects"` as `{"id": "od1", "from": "<family>", "source": "same-family-review" | "non-blind-score", "defect": "...", "fix": "..."}`. A same-family review comes from the maker's family; a non-blind score's defect comes from a family in `void_scores`. Each open defect fails the run until a counted blind scorer of this version answers it in its own entry: `"open_defects_checked": {"od1": "fixed"}` or `"refuted"`. A scorer who finds it still there lists it in its own `blocking_defects`. Send the open defects to the scorer with the packet, so its answer is in its raw output. The scorer's `refutations` line (its reason for each refuted defect) goes in the run log; `scores.json` has no field for it, and `gate.py` refuses unknown fields.
- **The one allowed rescore**: when two scorers' first totals (common or task) differ by more than 2 points, run one deciding check; either or both of the two families may rescore once. Offer the rescore to both families of that pair; each may take it or keep its first score. Keep the first entries and add each rescore as a second entry with `"rescore": true`, plus a top-level `"deciding_check": "<one line>"`. The rescore belongs to one pair of families that disagree: the script accepts a rescore from one family whose first total differs from another family's by more than 2, or from two families whose own first totals differ from each other by more than 2. It refuses two rescores from families that do not disagree with each other (with first totals 7, 7 and 10, the two 7s cannot both rescore) and any third rescore. A counted rescore replaces that family's first entry. If a rescore no longer lists a blocking defect that the same family's first entry listed, the script prints a note: check that the defect was fixed or refuted and record it in the run log. If both families keep their first scores, the deciding check still happened, but no entry says `"rescore": true`, so leave `deciding_check` out of the scores file (the script refuses it there) and record the check in the run log only. Without a rescore, a gap over 2 already means the lowest total is under 8, so the run fails.

A file with the same key twice is refused, so a later value can never overwrite an earlier one. Totals are shown rounded down (8.025 shows as 8.02). A file in the 0.5 format (separate lists of families) is refused with a pointer here.
