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

## Does this answer count?

This holds for every lane. Check in this order, **before you look at the scores**, so that no choice can follow a score. For a merge or an only candidate, the exception below comes first.

| What came back | What to do |
|---|---|
| Whole and blind, from the model on the roster, copied lines right | It counts. Enter it. |
| Only a copied line, the shape, or one needed field is missing or wrong | Ask once, in the same chat, for just that. Do not say what is wrong with a copied line. Never ask in a new chat or session: it would copy the lines from the message it has just been given. |
| Cut, or still wrong after that (first see the exception below); not blind; given by another model or one the app hides; it looked up the item, its maker or earlier scores | It is **void**. Follow the four steps below. |

- **Copied lines**: spacing, punctuation and capitals do not matter.
- **Needed fields**: every gate, every score, `blocking_defects` (`[]` or "none" is a complete answer) and an answer to each open defect in the packet that no other counted scorer has answered. An open defect listed under `blocking_defects` as still there is answered. Other lines may be empty.
- **Command-line and local calls** cannot be continued, even if the tool has a resume command. An answer that needs the repair is void at once, unless the exception below keeps it.
- **Not blind** means that the scoring AI was given a maker's name or an earlier score, in the message, in a comment or through memory. What the user knows does not void a score.
- **One exception, for a merge, or for the only candidate when one family builds: a failing answer is kept.** Before any repair, void or repeat, look at what came back, even if it is cut, in the wrong shape, or lacks a field or a copied line. If it is blind, from the roster's model, did not look up the item, its maker or earlier scores, and already fails the gate, the version fails. It fails on any one of these: an item under 7, a failed gate, a blocking defect (even if its fix was cut off), or a common or task total under 8 when you add up its complete item scores yourself, counting each missing item as 10. Write that in the run log without `gate.py`; no new score is asked for, so a strict score cannot be drawn again. A whole answer is entered as usual, and only a whole answer can take part in the one allowed rescore below. An only candidate that fails this way is fixed in step 5 and scored again as the merge; its first scores never stand.

**A void answer from a roster scorer:**

1. Keep it in the run log, add the family to `void_scores`, and copy each blocking defect with a fix into `open_defects` with the source `non-blind-score`.
2. Get a complete blind answer on the same version from the same model and lane, in a new session (another approved lane only if this one is out or can no longer be isolated): the whole message again, with those defects under [OPEN DEFECTS], without saying who raised them. If that one is void too, try once more: in smaller parts in a chat, with a longer context for a local model, the same message again for a command line. These are the "repeats" of Approval 1.
3. If there is still none, wait, or stop and report. The family sent something, so it is never `out` for this version, and nothing is ranked or gated without it.
4. The proposal names every void score with its totals and why it was void, so the user can see that no low score was swapped for a better one.

**A cut or incomplete review** (from an AI off the roster, or from the company that made this version) never goes into `void_scores`, because it gives no counted score. Keep it in the run log, carry its blocking defects under its own source, and ask once more if the plan allows. In an L job with counted scorers, then write "review incomplete" in the proposal, never "no defects found", and go on. In an M job or a one-family draft the review is the check itself: get one complete answer or stop and report.

## Checking a run with gate.py

`python3 <skill folder>/scripts/gate.py scores.json` applies the pass rule (exit 0 pass, 1 fail, 2 bad input). Build the file from the scorers' raw outputs, which stay in the run log, for exactly one version. `examples/sample-scores.json` in the repository root (not inside the skill folder) shows one.

### What the script checks, and what you check

| gate.py checks | You check and record in the run log |
|---|---|
| Arithmetic: exact weighted totals with no rounding (7.9999 is below 8), every gate `pass`, common and task totals >= 8.0 on the lowest scorer, every item >= 7, zero blocking defects | Which company trained each model. **The script cannot tell two names for one company apart**: it accepts a listed id exactly, or `other-<slug>` with your note, and judges no spelling |
| Structure: required fields, no unknown or repeated field, numbers in range, one version per file, plain names | Whether each entered score was blind |
| Roster as written: one maker, every scorer family has a counted blind score, every `out` family has an allowed cause and a check note, every open defect was checked by a counted scorer | Whether the roster is the one frozen at Approval 2. **If a family and its score are both left out of the file, the script still says PASS** |
| Notes are there: one line, 300 characters at most, three letters or digits at least | Whether each out note and company note is true |
| | Whether a family left off the roster really cannot do the job or be run with write isolation, or whether its other reason is true |
| | Whether the file copies every scorer output faithfully and leaves none out |

### The file

Every name (candidate, gate, task item, family id, open defect id) is 1-40 characters of `a-z`, `0-9` and `-`, starting with a letter or digit, lowercase only: a blind label `A` becomes candidate `a`, and a merge gets the file's `candidate` name.

- `"tier": "L"`, `"candidate"` (the one version this file gates, for example `merge-v2`; every scorer entry repeats it), `required_gates`, the five common `weights` unchanged, and `task_weights` (1-3 items summing to 100).
- `roster`: the frozen roster (SKILL.md section 1), each family once, as `{"family": "<id>", "role": "maker" | "scorer" | "out"}`.
  - `family` is the company that trained the model, one of these ids exactly: `anthropic`, `openai`, `google`, `xai`, `meta`, `mistral`, `deepseek`, `alibaba`, `moonshot`, `zhipu`, `microsoft`, `amazon`, `cohere`, `baidu`, `bytedance`, `tencent`, `nvidia`, `perplexity`. Any other company is `other-<slug>` (for example `other-reka`) with `"company_check": "<one line: how you checked who trained it>"`; a listed id may carry that note too. Product names (`claude`, `gpt`, `gemini`) are refused, but `other-claude` would pass as a new company, so check the names yourself. `other-unknown` is refused in the roster.
  - `maker`: exactly one, the family that made what is gated (for a merge, the family that merged it). Never enter its own score.
  - `scorer`: every other family that is not out. Each must have a counted blind score, or the run fails.
  - `out`: a family that sent nothing for this version, not even a cut or void answer, with `"cause"` `"quota"`, `"subscription-ended"` or `"connection-failed"` and `"checked": "<what you saw>"` (the limit message, the plan page, the second error after one retry). For any other reason that family must score. Write the note only after doing the check, and quote what you saw to the user. When exactly one scorer is left, the result is labelled single-family scoring; with none, the run fails.
- `scorers`: one entry per scorer family with `family`, `candidate`, `"blind": true`, `gates` (each required gate `"pass"` or `"fail"`; in a counted entry, a gate missing from the entry fails the run), `scores`, `task_scores` and `blocking_defects` (`[]` when none; each is a non-empty text or `{"defect": "...", "fix": "..."}`). Optional: `open_defects_checked`, the scorer's own `weighted` / `task_weighted` (the script recomputes them), `strength`, `biggest_failure_risk`, `unverified` (each text, or a list of text lines).
- `void_scores`: the families whose answer for this version was void. A void answer itself is not entered. Until a blind score made after the void one is in the file, the run fails. The script cannot see the order, so check the times in the run log.
- `open_defects`: `{"id": "od1", "from": "<family>", "source": "<source>", "defect": "...", "fix": "..."}`, with one of these sources:

| Source | Raised by |
|---|---|
| `same-family-review` | the maker's own family |
| `non-blind-score` | a family in `void_scores` |
| `off-roster-review` | a family that is not in the roster (`other-unknown` if the app hides whose model answered) |
| `fix-check` | the family that checked the merger's fixes, never the maker |
| `earlier-version` | anyone, on the version before a revision or on the candidate the merge started from: carry over every open defect not marked `refuted` and every blocking defect its scorers named |

Each open defect fails the run until a counted blind scorer of this version answers it in its own entry: `"open_defects_checked": {"od1": "fixed"}` or `"refuted"`. A scorer who finds it still there lists it in its own `blocking_defects`. The scorer's `refutations` line goes in the run log; `gate.py` refuses unknown fields.

### The one allowed rescore

When two scorers' first totals (common or task) differ by more than 2 points, run one deciding check; either or both of the two families may rescore once. Offer the rescore to both families of that pair; each may take it or keep its first score.

- The deciding check is yours: settle the disputed point by test, source or calculation. A rescorer gets the finding, never a score, in a new isolated session.
- Keep the first entries, add each rescore as a second entry with `"rescore": true`, and add a top-level `"deciding_check": "<one line>"`. A counted rescore replaces that family's first entry.
- The rescore belongs to one pair of families that disagree. With first totals 7, 7 and 10, the two 7s cannot both rescore.
- If a rescore no longer lists a blocking defect from the first entry, the script prints a note: check that the defect was fixed or refuted and record it.
- If both families keep their first scores, leave `deciding_check` out of the scores file (the script refuses it there) and record the check in the run log only. Without a rescore, a gap over 2 already means the lowest total is under 8, so the run fails.

A file with the same key twice is refused. Totals are shown rounded down (8.025 shows as 8.02).
