# Worked example (fictional)

**Job:** rewrite the landing page hero for a small online bakery's new subscription box. The owner will see it and it affects sales, so it is **L**.

## Step 0: criteria meeting
- **Model inventory and roster.** The chair lists every model the owner can use under their current plans (three families) and gives each one a role or a written reason for having none. The table goes in the run log only:

  | Family (company id) | Model | Role | Why | How the company was checked |
  |---|---|---|---|---|
  | anthropic | newest top model | chair, maker, then merger | talks to the owner and can read past notes | provider's model page |
  | anthropic | an older, smaller model | none | the newest model covers it; same family as the maker, so it cannot score | provider's model page |
  | google | newest top model | maker, then scorer of the merge | strong at short marketing copy; did not merge | tool's about screen |
  | google | a fast model | research | checks the shop's published delivery days for the "no unconfirmed claims" gate | tool's about screen |
  | openai | newest top model | scorer | did not make anything, so it scores both drafts and the merge | provider's model page |
  | openai | a second coding model | none | quota spent this week (limit message seen at 09:10) | provider's model page |

  In the scores file the roster becomes `anthropic` maker, `openai` and `google` scorers. Every family that did not merge scores the merge, so nobody is `out`.
- Look back: last season's hero copy, which the owner said was "too cute".
- **Approval 1 (before any outside model is called):** the chair shows a de-identified summary and the call plan: "OpenAI and Google models will see this summary, the criteria proposals, the final rubric, the brief, blinded drafts, the merge, a fix check and one allowed rescore only; no customer data; two rounds of proposals, one retry each." Owner approves.
- Round 1: three families propose gates and task items separately. Gates proposed: "no price or delivery claim the shop has not confirmed" (all three) and "change only the hero section" (two of three). Task items: two of three name *clarity of offer*; two name *brand fit*; one names *SEO keywords*.
- Round 2: the chair strips names, shuffles the proposals and shows them to all three. Adopted (2 or more agree): both gates (`no-unconfirmed-claims`, `within-scope`), `clarity-of-offer` 60, `brand-fit` 40. *SEO keywords* stays a split issue.
- **Approval 2 (before building):** the owner sees the brief and the final rubric (two gates + five common items + two task items) together, plus the split issue, and approves. Building starts only now.

## Steps 1 to 3
- Same brief to two makers (Anthropic, Google), each in its own folder. Both pass the must-have checklist.

## Step 4: blind cross-review
- The chair shuffles the two drafts and copies them by hand with `cp` into a new folder under the temp folder (`P=$(mktemp -d)`) as `$P/A.md` and `$P/B.md` (UTF-8, LF line endings, no byte order mark, one final newline), and writes which is which in the run log, outside that folder. Reading both copies with `references/blinding-checklist.md`, the chair finds a closing "Drafted by …" line in one draft and a model name in a comment in the other, and deletes both lines by hand. The chair then runs `diff -u … | cat -v` between each copy and its source (only the two deleted lines differ) and `cmp $P/A.md $P/B.md` (they differ), and records in the run log what was changed. Each family gets its own copy of the packet, its tools cannot read the originals or the run log, and each score is saved outside every packet folder.
- Each draft is scored by the families that did not make it. Draft B (lowest score 8.1) ranks above A (7.6).

## Step 5: merge
- The chair (Anthropic) starts from B, fixes B's one note and transplants A's stronger call to action.
- **Step 3 again:** the merge goes back through the must-have checklist (hero only, no unconfirmed price or delivery claim) before anyone scores it. It passes.
- The merge is one file; the chair copies it as `A.md` into another new temp folder, reads it with the checklist for maker clues, checks it against its source with `diff -u`, and it is scored by OpenAI and Google, the families that did not merge it.

## Step 6: gate
```
$ python3 skills/atelier/scripts/gate.py examples/sample-scores.json
FAIL (lowest common: 8.02, lowest task: 7.80, other families: 2, candidate: merge-v1)
 - scorer 2 (google): task weighted 7.80 < 8
```
Both scorers marked the two required gates pass and the common score passes, but the Google scorer's task score (`brand-fit` 7.5) does not. If the Google score were missing, the gate would still fail, because Google is a `scorer` in the roster. One revision (`merge_rev = 1`): the merger fixes only what that scorer flagged (a pun that clashes with the brand voice), another family checks the fix, the step 3 checks are rerun, and both other families score the new version (`merge-v2`, a new scores file) from scratch. Both now give 8.0 or more on common and task, every item is 7 or more, both gates pass and there are no blocking defects → present to the owner with a "please try this" list (read it aloud on a phone).

## Step 7: run log
`2026-12-01 | hero copy | L | makers: <anthropic-model-name>, <google-model-name>; scorers: <openai-model-name>, <google-model-name> | 50 min | first gate: fail | rework: 1 | late defects: none | final common / task (lowest scorer): 8.2 / 8.4 | proposed`

Real runs write the exact model names here; this file uses placeholders. The pun was caught by the gate in step 6, so it counts as rework, not a late defect.
