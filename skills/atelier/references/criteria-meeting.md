# Step 0: criteria meeting

Decide how the result will be judged **before** anyone builds it. A rubric written after seeing the candidates bends toward one of them. The order is: list and pick, look back, Approval 1, entry check, rubric rounds, Approval 2.

## 1. List and pick the team

1. **Ask the user once**: "Which AIs can you use: paid, free, and installed on this computer?" Do not assume any company. Look through `free-ais.md` for free ones they may have forgotten and offer those once.
2. **List every model** each family offers there today, from the tool's settings, model menu or `--help`. This is a local listing: it sends no job content, and all listings go in one local request.
3. **Fill in the table** below, one row per model.
4. **Weigh each AI for this job**: what it is good at, whether it brings another company's eye, how much text it can read, its lane, the data rule, the limits it has left, and how much pasting it costs the user. Use the run log and the provider's page; mark a guess as a guess. AIs that make pictures, video or sound, or that search, are candidates for the part they do well.
5. **Pick the team**, from two companies up to all of them. Add an AI when it would build something different, catch what the others miss or do one part better; stop when another would add only waiting or pasting. If in doubt about a subscription the user pays for, include it.
6. **Give each a role**: chair, maker, scorer, reviewer (hunts defects in its own company's work, or from off the roster) or research (facts, pictures, other parts), with a one-line reason. Fill chair, merger and makers in the order of `fallbacks.md`, "Who covers what", even when nobody is missing. No role also needs a reason: "considered, not chosen: adds four pastes and no new skill for a one-page note", quota spent, cannot do this kind of job, the maker's own family, a newer model covers it. "It scores low", "it is strict" and "not needed" are not reasons.
7. **Check the company** for every family: which company trained the model, and how you know (the provider's model page, the tool's about screen). The scores file uses a listed id or `other-<slug>` with that note (`scorecard.md`).

Who is on the roster, who may be left off it and when it freezes is in SKILL.md section 1. Keep the table in the run log only, never in briefs or scorer packets.

| Family (company id) | Model | Lane | Paid or free | May train on the text | What it adds to this job | Role, or "not chosen" | Reason | How the company was checked |
|---|---|---|---|---|---|---|---|---|
| | | cli / chat / local | | on / off / not checked | | | | |

"Off" means the user looked at the setting. "Not checked" counts as on.

The chair is usually the family the user is chatting with, because it can read past logs and talk to the user. Its decisions never override the approval rules.

## 2. Look back

- Find how similar past work was built and judged: earlier briefs, rubrics, scores, what failed late. Read past logs yourself, after asking if they may hold private text.
- Optionally add public references. Search with no names, private details or real figures.
- Stop when you can name one prior example or public reference per rubric item you expect, or after one pass finds nothing new.

## 3. Approval 1: the call plan

Show the whole candidate list first, so the user can add or drop an AI. Then show a summary with names and private details removed, and this plan for the whole job:

- which family sees which text, in which role and lane: the entry-check text, rubric proposals, the final rubric, the brief, blinded candidates, the merge, fix checks, and any same-family review, off-roster review or rescore;
- which accounts are free or may train on the text, which chats have no switch for web search (a search company may then see parts of the text), and any cost;
- the backup lane each family may use, and what each AI does instead if it fails the entry check;
- repeats: up to two per scorer and version if an answer is void (`scorecard.md`);
- how many messages the user will paste by hand;
- the backup chair (`fallbacks.md`).

Call no external AI before the user says yes.

## 4. Entry check

This tests, the same way for every family on the roster, whether it can read and score this kind of item. The chair's own family takes it too.

1. **Write one made-up text**, about as long as the real packet and of the same kind, with no real facts, a short rubric and two planted blocking defects: a missing must-have, and two statements that contradict each other, one near the start and one near the end.
2. **Send every family the same words**, through the lane, model and kind of chat it will use for the job, with check lines (`chat-relay.md`) and in as many parts as the real packet.
3. **It passes** if the answer counts by the rules in `scorecard.md` and names both planted defects.
4. **One retry.** After a second failure the family is left off the roster with the reason "failed the entry check: <which part>", and does only what the approved plan gives it for that case. It cannot make a candidate or a merge. If it is the chair's own family, it still chairs, and another roster family merges. Tell the user and count the roster again; adding another AI needs a new approval and its own check. The scores given in this check are never a reason to change the team.

A family that passed before with the same model, lane and kind of job, on a text at least as long in at least as many parts, need not repeat it; name that run in the run log. Keep every raw answer there.

A limit or a lost connection is not a failed check: the family stays on the roster as `out` for that cause and takes the check before its first score. If it then fails twice after building started, it stays on the roster (SKILL.md section 1): try another approved lane of that company, or stop and report.

The check shows that an AI can follow the packet, not that its judgement is good.

## 5. Rubric rounds

Every roster family takes part, and any other AI to which the approved plan gives this role.

- **Round 1.** Each one proposes, without seeing the others, pass/fail gates and 1 to 3 task items with weights summing to 100, an "8 looks like" line and how to check each. If they agree, skip round 2.
- **Round 2.** Strip names, shuffle and show the proposals to every family. Adopt only what two or more share. Keep splits as named issues.
- **Still split** (no shared item, or different weights or criteria): draft 1 to 3 task items yourself, preferring what two proposals matched, record why and show the issues to the user with the final rubric.

The final rubric has three parts: **gates** (pass/fail), the **five common items** in `scorecard.md`, unchanged, and the **task items**. Name gates and items in lowercase with hyphens, so the rubric and the scores file match.

## 6. AIs that are not on the roster

Send an AI off the roster nothing, not even public text, unless the approved plan names that AI, this role and this material. With that approval it may do research, propose the rubric, or read a blinded version for blocking defects, if the data rule allows the text and it is isolated.

Its scores are not entered. Collect such reviews, and any same-family review, before the packet goes to the counted scorers, so that each blocking defect with a fix is in that packet as an open defect (`off-roster-review` or `same-family-review`). If the app hides whose model answered, write `other-unknown` in `from`.
