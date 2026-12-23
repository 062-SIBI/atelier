# When a family is missing

## Who is out

A family is **out** for a version when both are true:

- its quota is spent, its subscription is gone, or its connection fails again after one retry, and you have checked that;
- it sent nothing for this version. A cut or void answer counts as sent (`scorecard.md`), so that family is not out for that version.

A family that cannot be isolated is not out. Before building starts it is left off the roster; after that the run waits or stops (SKILL.md section 1).

## What to do

1. **Try its other lanes first**: its web chat, or an open-weight model it trained, on the user's computer. The approved plan must cover that lane, the data rule must allow the text, and the model there must be isolated and pass the entry check. Change lanes only when the lane is out or can no longer be isolated, never because of a score; a rescore uses the same model and lane as the first score. Say in the proposal that the family scored through a substitute lane.
2. **No lane works**: go on with the others, except where SKILL.md step 5 says to wait. Note when a quota resets. Wait only if the user said so in advance. But if the missing family is the only one left to score, ask the user once whether to wait.
3. **Label it**: put `Fallback run: <missing family>, <cause and what was checked>, <family that covered>` at the top of the run log and the proposal. Name families there, never models.
4. **Mid-job**: keep finished candidates and valid scores, drop a cut-off candidate, and if one candidate is left, a family that did not make it builds a new one. If no other lane can build, follow "Only one family can build".
5. **Next version**: out is decided for each version. A family that is back scores the next one. Its old score stays on record and never counts for a new version.

## Who covers what

This works for any set of companies. Fill the roles in this order and write the reason in the run log.

1. **Chair and document merge**: the family whose tool the user is talking to; if it is out, the backup chair.
2. **Code merge**: a family with a coding tool that has a write sandbox. If several do, the one with the best record on similar jobs; with no record, pick before you see any candidate.
3. **Makers**: different companies whose lane can deliver the whole candidate. Code needs the cli lane, or a local model with a write sandbox. With four or more families, keep at least one that makes nothing.
4. **Everyone else** scores, proposes the rubric or does research.

Scoring is not decided by these rules: every roster family that did not make a version scores it.

**Backup chair.** A chair that has run out cannot explain the handover, so name the backup at Approval 1: another family whose tool can read local files. Give the user one line to paste into it: "Continue the atelier run in <folder>: read <path to SKILL.md> and the run log there." The backup is an outside AI too, so say what it will read and whether its account may train on it, and keep private text out of that folder. If no other tool can read local files, say that there is no backup.

## Two families

- Each builds one candidate and scores the other's, the chair's family in a fresh session. There is no 2-point rescore.
- Start the merge from the candidate with fewer blocking defects. If tied, start from the one labelled A, because labels are drawn before any score.
- The family that made the starting candidate also does the merge, in its own lane (in a chat, one more message to paste, and a full answer to bring back). The other family scores it. Otherwise the only scorer would be judging mostly its own text.
- Before that, a fresh session of the merging family reviews the merge. Every blocking defect it finds goes to the scorer as an open defect (`same-family-review`).
- Label the proposal "single-family scoring". The gate is unchanged.

## Only one family can build

For example one coding tool plus web chats on a code job. It builds the only candidate, and every other roster family scores it blind. Its blocking defects are fixed in step 5 (an instant fail follows step 4, item 6), and the result is scored as the merge, with that family as `maker`. If nothing had to be changed, the first scores stand. Label it "single candidate". The gate is unchanged.

## One family

Offer the free AIs in `free-ais.md` first: with one more company a real gate is possible. If the user would rather not:

- **S** is unchanged.
- **M**: another top model of the same family reviews in a fresh session ("same-family review"), or the same model with no context ("same-model fresh review").
- **L** cannot pass the gate. Make it the M way and present it as a "reference draft (same-family review)". The user decides whether to use it or rerun later.

## None

Stop. Tell the user why and when each family can be used again.
