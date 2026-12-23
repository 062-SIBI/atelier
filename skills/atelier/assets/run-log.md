# Run log

If a family is out, keep this line at the top (families, not models):

`Fallback run: <missing family>, <cause and what was checked>, <family that covered>`

Keep model names here, never in the blinded text sent to scorers.

| Date | Job | Tier | Makers (exact models) | Scorers (exact models) | Time | First gate | Rework | Late defects | Final common / task (lowest scorer) | Result |
|---|---|:-:|---|---|---|:-:|:-:|---|---|---|
| YYYY-MM-DD | | L | | | | pass/fail | 0/1 | | 8.1 / 8.4 | proposed / reported short |

Model inventory and roster (step 0: paid, free and local). Every family and model gets a role or a written reason for having none:

| Family (company id) | Model | Lane | Paid or free | May train on the text | What it adds to this job | Role this run | Why | How the company was checked |
|---|---|---|---|---|---|---|---|---|
| | | cli / chat / local | | on / off / not checked | | maker / scorer / reviewer / research / chair / not chosen / none | | |

Roster frozen at Approval 2 on <date, time>: <every family id>. Compared with the roster of each scores file: <version, yes>.

Entry check: <family>, <model>, <lane>, pass / failed twice (<which part>) / passed earlier in <run>.

Isolation: <family>, <tool or app>, cannot write <how>, memory <off: how>, custom instructions <off: how>, connected apps <off: how>, seen by the user on <date>; web search <off: how / no switch, approved for text the user would publish>.

Blinding (step 4): files sent, the clues the chair found with `references/blinding-checklist.md` and fixed by hand, and "every copy read before sending: yes".

Scores set aside (never entered in the scores file): <family>, <version>, <why it is void: what you saw>, <its totals>, <its blocking defects, copied to open_defects as od…>

Raw scorer outputs: keep each one whole, here or in a file this log names.

Chair decisions and reasons:
- 
