# When a family drops out

A family counts as out when: its quota is spent, its subscription is gone, or its connection fails again after one retry. If one product of a company is out (for example the coding CLI) but you cannot call another product of the same company directly, treat the whole family as out.

A family whose tools can neither run without write access nor take pasted text in a session with file and shell tools off is not out: leave it off the roster for this job, write "write isolation unavailable" as its reason in the step 0 table, tell the user, and go on with the remaining families under the rules below.

**Default:** carry on with the families you have. If it is a quota, note when it resets. Wait only if the user said in advance "wait for that model". Put `Fallback run: <missing family>, <cause and what was checked>, <family that covered>` at the top of the run log and of the proposal. Name families here, never models: the proposal carries no model names.

**Mid-job:** keep candidates and scores already made. Drop a cut-off candidate. If only one candidate is left, a family that did not make it builds a new one. Whether a family is out is decided for each version: a family that is back before a later version is scored scores that version.

## Who covers what

Use the table first for the roles it assigns (chair, merge, makers and the extra roles in the last column): the families it names follow the method's own source, so whenever a family it names for one of those roles is available, that family takes it. Another family from the step 0 inventory takes one of those roles only when the table leaves it open, for example when the family the table names is out too, and only if it can do the job. Scoring is not decided by this table: every roster family that did not make a version still scores it (step 0, `criteria-meeting.md`).

| Missing | Chair and document merge | Code merge | L candidates | Other roles |
|:-:|:-:|:-:|:-:|---|
| Anthropic | OpenAI (Codex CLI session) | OpenAI | OpenAI and Google, one each | Each scores the other's candidate (every other roster family scores too) |
| OpenAI | Anthropic | Anthropic | Anthropic and Google, one each | Briefs and copy: Anthropic |
| Google | Anthropic | OpenAI | Anthropic and OpenAI, one each | Design review: Anthropic; red team: OpenAI |

## Two families

- Each family builds one candidate (three-candidate jobs become two).
- Each candidate is scored by the other family (Anthropic in a fresh session). With one scorer per candidate, skip the 2-point rescore rule.
- The two candidates were scored by different scorers, so the totals are not directly comparable: start from the one with fewer blocking defects; if tied, the chair picks and writes why.
- The merge is scored by the family that did not merge it. The gate is unchanged. Label the proposal **"single-family scoring"**. In the scores file for `gate.py`, the roster has the merging family as `maker`, the other as `scorer`, and each family that is out as `out` with its cause and what you checked (see `scorecard.md`), written only after that check was done. `gate.py` then labels the result single-family scoring.

## One family

- S unchanged.
- M: another top model of the same family reviews in a fresh session ("same-family review"). If none, the same model in a fresh session with no context ("same-model fresh review").
- L: no independent competition or cross-scoring is possible, so nothing counts as passing the gate. Make it the M way and present it as **"reference draft (same-family review)"**. The user decides whether to use it or rerun when families return.

## None

Stop. Tell the user why and when each family can be used again.
