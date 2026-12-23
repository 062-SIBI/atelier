# Worked example (fictional)

**Job:** rewrite the landing page hero for a small online bakery's new subscription box. The owner will see it and it affects sales, so it is **L**.

## Step 0: criteria meeting
- **Model inventory and roster.** The chair lists every model the owner can use under their current plans (three families) and gives each one a role or a written reason for having none. The table goes in the run log only:

  | Family (company id) | Model | Lane | Paid or free | May train on the text | What it adds to this job | Role, or "not chosen" | Reason | How the company was checked |
  |---|---|---|---|---|---|---|---|---|
  | anthropic | newest top model | cli | paid | off | knows the shop's past copy | chair, maker, then merger | talks to the owner and can read past notes | provider's model page |
  | anthropic | an older, smaller model | cli | paid | off | nothing new | none | the newest model covers it; same family as the maker, so it cannot score | provider's model page |
  | google | newest top model | cli | paid | off | short marketing copy | maker, then scorer of the merge | another company's draft | tool's about screen |
  | google | a fast model | cli | paid | off | quick look-ups | research | checks the shop's published delivery days for the "no unconfirmed claims" gate | tool's about screen |
  | openai | newest top model | cli | paid | off | an eye on both drafts | scorer | makes nothing, so it scores both drafts and the merge | provider's model page |
  | openai | a second coding model | cli | paid | off | nothing for copy | none | quota spent this week (limit message seen at 09:10) | provider's model page |

  In the scores file the roster becomes `anthropic` maker, `openai` and `google` scorers. Every family that did not merge scores the merge, so nobody is `out`.
- Look back: last season's hero copy, which the owner said was "too cute".
- **Approval 1 (before any outside model is called):** the chair shows a de-identified summary and the call plan: "OpenAI and Google models, and a fresh Anthropic session that cannot see the chair's notes, will see the entry-check text, this summary, the criteria proposals, the final rubric, the brief, blinded drafts, the merge, a fix check and one allowed rescore only; no customer data; two rounds of proposals, one retry each (the entry check included); up to two repeats per scorer if an answer is void; all accounts are paid with training off and stop at the plan's limit; if a command-line tool stops, that company's web chat takes over; nothing else to paste by hand; Codex is the backup chair and would read the run log; a family that fails the entry check only proposes the rubric." Owner approves.
- **Entry check (after Approval 1, before building):** all three families read the same made-up hero text with two planted defects. All three return the full score block, copy the check line and the last sentence, and name both defects, so the roster stands. The results go in the run log.
- Round 1: three families propose gates and task items separately. Gates proposed: "no price or delivery claim the shop has not confirmed" (all three) and "change only the hero section" (two of three). Task items: two of three name *clarity of offer*; two name *brand fit*; one names *SEO keywords*.
- Round 2: the chair strips names, shuffles the proposals and shows them to all three. Adopted (2 or more agree): both gates (`no-unconfirmed-claims`, `within-scope`), `clarity-of-offer` 60, `brand-fit` 40. *SEO keywords* stays a split issue.
- **Approval 2 (before building):** the owner sees the brief and the final rubric (two gates + five common items + two task items) together, plus the split issue, and approves. The roster is frozen in the run log and building starts only now.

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
 note: not checked by this script (the chair's record): ...
```
Both scorers marked the two required gates pass and the common score passes, but the Google scorer's task score (`brand-fit` 7.5) does not. If the Google score were missing, the gate would still fail, because Google is a `scorer` in the roster. One revision (`merge_rev = 1`): the merger fixes only what that scorer flagged (a pun that clashes with the brand voice), another family checks the fix, the step 3 checks are rerun, and both other families score the new version (`merge-v2`, a new scores file) from scratch. Both now give 8.0 or more on common and task, every item is 7 or more, both gates pass and there are no blocking defects → present to the owner with a "please try this" list (read it aloud on a phone).

## Step 7: run log
`2026-12-01 | hero copy | L | makers: <anthropic-model-name>, <google-model-name>; scorers: <openai-model-name>, <google-model-name> | 50 min | first gate: fail | rework: 1 | late defects: none | final common / task (lowest scorer): 8.2 / 8.4 | proposed`

Real runs write the exact model names here; this file uses placeholders. The pun was caught by the gate in step 6, so it counts as rework, not a late defect.

## The same job with one paid AI and free ones

The owner pays for one AI only (here Anthropic's) and has free accounts with others. The chair asks which AIs they can use, weighs all seven for this job, and picks six. At Approval 1 nobody has been tested yet, so the table the owner sees gives planned roles:

| Family (company id) | Model | Lane | Paid or free | May train on the text | Planned role | Reason | Entry check |
|---|---|---|---|---|---|---|---|
| anthropic | newest top model | cli | paid | off (owner checked) | chair, maker, merger | the tool the owner is talking to | to do |
| google | newest model the free plan offers | chat | free | on | maker, scorer | its lane can deliver a document | to do |
| openai | newest model the free plan offers | chat | free | off (owner checked) | scorer | makes nothing, so it scores every version | to do |
| xai | newest model the free plan offers | chat | free | not checked, so treated as on | scorer | another company's eye on the offer | to do |
| other-upstage | the model named on the page | chat | free | on | scorer | reads Korean copy well (a guess) | to do |
| mistral | newest model the free plan offers | chat | free | on | scorer | another company's eye, short packet | to do |
| deepseek | newest model the free plan offers | chat | free | not checked | not chosen | considered: five other companies already score one hero section, and a sixth adds only pasting | not invited |

- **Data rule:** some of these may train on the text, so the packet holds only what the shop would put on its public site. The subscription price, which is not public yet, is a placeholder.
- **Approval 1** shows the whole table, DeepSeek included, so the owner could add it. It also says that the owner will paste up to seven messages into each of the five chats: the entry check, the rubric proposal, a second round if the proposals split, the candidates and the merge, plus one more if the entry check is retried and one more if the merge is revised. Google's chat also builds, which adds two or three. A fix check, a rescore or a resend of a void answer (up to two per scorer) would add one each. The plan also says what happens if an AI fails the entry check: it makes and scores nothing, but it still proposes the rubric, checks facts and reads the blinded merge once for defects off the roster; if that is Google, OpenAI makes the second candidate instead. The owner approves that too, and checks in each of the five apps that memory, custom instructions, connected apps and web search are off. Mistral's app alone shows no switch for web search, so Approval 1 also says that a search company may see parts of that text; the new hero copy is public material and is not online yet. There is no backup chair, because no other tool of the owner's can read local files: if the Anthropic plan runs out, the run waits.
- **Entry check, after the owner approves and before anything is built:** Anthropic, Google, OpenAI and xAI pass the first time and Upstage on its one retry. Mistral fails twice: each time a check line is missing, and the one same-chat repair does not bring it back. The chair writes the results in the run log, takes Mistral off the roster with that reason and tells the owner. Mistral now does what the approved plan gives it for that case: the rubric proposal, fact checks and one off-roster review of the merge.
- **Approval 2** freezes the roster in the run log: anthropic, google, openai, xai, other-upstage. Building starts.
- **If something breaks later:** say that during the candidate round the xAI app gets a new memory feature that cannot be switched off. Building has started, so xAI stays on the roster. The chair looks for another approved lane of xAI, and if there is none it waits or stops and reports. It does not go on with four families: with xAI and its score both left out of the scores file, `gate.py` would still print PASS, so the chair compares every scores file with the frozen roster.
- **Candidates and the merge** are scored by every roster family that did not make them. OpenAI, xAI and Upstage score both candidates, Google scores Anthropic's, and a fresh Anthropic session scores Google's. All four families that did not merge score the merge.
- Mistral's review of `merge-v1` named one blocking defect with a fix. Its scores are not entered. The defect goes to the four scorers with the packet, OpenAI finds it still there, and `merge-v1` fails. The merger fixes the point once (`merge_rev = 1`), OpenAI checks the fix, and all four families score `merge-v2` from scratch. The defect was raised on `merge-v1`, so it goes into the new scores file with the source `earlier-version`, and OpenAI and Google, scoring blind, both mark it fixed.

```
$ python3 skills/atelier/scripts/gate.py examples/sample-scores-many.json
```
This made-up file passes: the lowest of the four scorers gives 8.12 common and 8.00 task.
