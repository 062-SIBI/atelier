# Step 0: Criteria meeting

Decide how the result will be judged **before** anyone builds it. A rubric written after seeing the candidates bends toward one of them.

## When

At the start of every L job, before step 1.

## 0. Model inventory and roster (chair)

The point of the method is to use every subscription and AI the user already has. This step makes that concrete.

- For each family, list every model the user can use under their current subscriptions. Read it from each tool's settings, model menu or `--help` on the user's computer. This is a local listing, not a prompt: it sends no job content, and all listings go in one local request.
- Give every family, and every model in it, a role for this job: maker, scorer, reviewer (same-family defect hunting), research (facts, references, edge cases) or chair, each with a one-line reason. A model or family with no role needs a written reason: its quota is spent, it cannot do this kind of job (for example a model with no file access asked to edit code), it is the maker's family so it cannot score, or a newer model of the same family covers it. "Not needed" is not a reason.
- The roster in the scores file lists every family in this table that has a model able to read and score this kind of item. A family with no such model (it cannot do this kind of job), or one that cannot be run with write isolation (SKILL.md section 1), is left off the roster, with that reason written in this table; it is not marked out, because out has only the three causes below. Whether a family left off really cannot do the job, or really cannot be run with write isolation, is your check, not the script's.
- Every family on the roster that did not make a version scores that version unless it is out for an allowed cause (quota, subscription ended, connection failed after one retry; see `fallbacks.md`). Being slow, expensive or likely to score low is not a cause.
- Each family's tool chooses its own models within that list in its first approved call, newest top model first. Do not switch models silently; if the intended one is missing, tell the user.
- Write down which company trained each model and how you checked (the provider's model page, the tool's about screen). An app or reseller that serves another lab's model does not make a new family: the family is the company that trained the model. Record this for every family, a listed company as well as `other-<slug>`. In the scores file each family is a listed id or `other-<slug>`; `other-<slug>` must carry that note as `company_check`, and a listed id may (`scorecard.md`). The gate script cannot tell two names for one company apart; this note is the check.
- A model from the maker's or merger's own family may hunt for defects, but its scores never count toward the gate. Any blocking defect it reports with a fix goes into the scores file as an open defect and stays open until a blind scorer from another family confirms it fixed or refutes it.
- Put the table in the run log only, never in briefs or scorer packets.

| Family (company id) | Model | Role | Reason | How the company was checked |
|---|---|---|---|---|
| | | | | |

## 1. Look back first (chair)

- Find how similar past work in the same project was built and judged: earlier briefs, rubrics, scores, what failed late.
- If past conversation logs exist and you can read them, read them yourself. Ask the user to open something only when you cannot.
- Carry over earlier references and lessons. If nothing exists, treat it as a new kind of task.
- Optionally add public references (well-regarded examples, standards). Search with no names, private details or real figures in the query.
- Stop looking when you can name at least one prior example or public reference per rubric item you expect, or after one pass finds nothing new.

## 2. Approval before the meeting

Show the user a short meeting summary with names and private details removed, plus the external-AI plan for the whole job (which AI sees which text: criteria proposals, the final rubric, the brief, blinded candidates, the merge, fix checks, any same-family defect review and any allowed rescore). Do not call any external AI until the user approves this plan. Keep this approval separate from the approval of the brief and final rubric in section 5: that one comes after the meeting, and building starts only after it.

## 3. Round 1: separate proposals

Each family proposes, on its own and without seeing the others:
- gate conditions (pass/fail),
- 1 to 3 task-specific items with weights summing to 100, an "8 looks like" line and how to check it.

The five common items in `scorecard.md` always stay. If the proposals already agree, skip round 2.

## 4. Round 2: blind merge

- The chair strips names, shuffles the proposals and shows them to every family.
- Adopt only what two or more proposals share.
- Keep splits as named issues.

**If they still split** (no shared task item, or weights or "8 looks like" differ): the chair drafts 1 to 3 items with weights summing to 100, preferring anything two proposals matched, and records why. The issues go to the user with the final rubric.

## 5. The final rubric

- **(a) Gates:** pass/fail conditions.
- **(b) Common score:** the five items in `scorecard.md`, unchanged.
- **(c) Task score:** 1 to 3 items, weights summing to 100, each with "8 looks like" and how to check it.

Pass = every gate, common weighted score ≥ 8.0 **and** task weighted score ≥ 8.0 from **each** scorer from another family, every item ≥ 7, zero blocking defects.

Task items are required for L.

**Approval 2:** the user approves the brief and the final rubric together. Building starts only after this approval.

**Evidence split:** gates and scores use evidence an AI can check in advance. Things only the user can feel by using it go into a separate "please try this" list after the proposal.

## 6. Changing the rubric mid-job

Needs the user's re-approval. Rescore everything already scored under the new rubric. Record the reason and the before/after.

## 7. Who chairs

The family that can read past logs and talk to the user, usually the one the user is chatting with. If that family drops out, see `fallbacks.md`.

Chair decisions on direction never override the approval rules (rubric changes, external sends, running things on the user's machine).
