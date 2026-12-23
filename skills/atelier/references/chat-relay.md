# Using an AI that only has a web or app chat

The user carries the text by hand; the chair does everything else. Never script a web chat, and never use extra accounts to get past a free limit.

## Before the first message

1. **The plan covers it.** Approval 1 names this AI, its role, whether it is free and whether it may train on the text. If training is on or not checked, send only text the user would be willing to publish; if the job cannot be described that way, leave the AI off the roster. On a paid account, check on the billing page that automatic top-up is off; if it cannot be turned off, do not use this chat.
2. **The chat can be isolated.** Go through "What the user does", steps 1 and 2, with the user before anything is sent, and write in the run log how each thing was switched off.
3. **The user knows the pasting.** An L job usually takes four to six messages per scoring AI: entry check, one or two rubric rounds, candidates, merge, and one more if the merge is revised. An AI that also builds takes two or three more, one more again if it merges, and one for a fresh review of its own merge in two-family mode. A packet in parts counts once per part, and each retry, resend, fix check or rescore is one more.

## What the chair prepares

One message per AI and step, in a code block the user can copy whole. If the text itself holds ``` lines, use a longer fence.

1. **Above the block**, write which AI to paste it into and which step this is.
2. **First line of the block**: a check line of four random words.
3. **Then** the instructions (`assets/scorer-prompt.md` or `assets/maker-prompt.md`), the rubric (never for a maker), the brief and the text. Paste text, not files: a file can carry an author name. Leave out maker names, label notes and earlier scores.
4. **Too long for one message?** Split it as "part 1 of 3" and so on, tell the AI to wait for the last part, and put the output instructions there. Every part starts with its own check line, and every part except the last ends with another one.
5. **Last line, for a scorer or reviewer**: "Fill in only the [OUTPUT] block. After it, copy word for word every check line in order, then the last sentence of the last text being scored. Do not search the web; if you looked anything up, list it." A reviewer's [OUTPUT] block has only `blocking_defects` and `unverified`, and on a re-review each earlier defect: fixed or not.
6. **For a maker**, in place of the "Write your result to" line: "Give the whole document as your answer, with nothing before or after it." If it stops short, ask once in the same chat to go on. Save the answer unchanged as that maker's candidate.

The copied lines show whether the AI read the whole message. For example, with three parts: part 1 has "amber kite seven moss" and "copper lake one owl", part 2 "polar drum nine fern" and "silver hat five plum", part 3 "velvet oak two rain". An answer with only the first, second and fifth lines did not get part 2. One without the second lost the end of part 1. Command-line and local models get the same check line and the same last line.

## What the user does

1. **Open a new chat outside any project**, and check on the screen that memory, custom instructions and connected apps are all off. A temporary mode is enough only if the app says it uses none of the three. A feature the app is shown not to have counts as off; if you just cannot find the switch, it counts as on. **If any of the three cannot be turned off, paste nothing** and tell the chair.
2. **Turn web search off**, except for a research message. Pick the strongest model the plan offers.
3. **Paste the message.** Copy the whole answer back unchanged, with the model name the screen shows. Add no comments, and do not ask the AI to reconsider.

**If the app has no switch for web search**, an instruction not to search is not a guarantee: the app may still send words from the text to a search company. Use another isolated lane of that company. If there is none, use this chat only when the user would be willing to publish the text and Approval 1 says that a search company may see parts of it. The item must not be findable online under its own words, or the scorer could find its maker or its earlier scores. Otherwise treat the chat as one that cannot be isolated (SKILL.md section 1). An answer that shows it looked up the item, its maker or its earlier scores is void.

## When the answer comes back

Save it whole in the run log with the date, the lane and the model name shown. Then go to `scorecard.md`, "Does this answer count?". If the free limit stopped the AI before any part of an answer came back, see `fallbacks.md`.

## When the chair itself has no command line

This is the case in a chat app such as Claude.ai, where the skill can be installed but no other tool can be called.

- Ask the user which model names each app shows; do not guess the list.
- Use the chat lane for every family, your own included: the user opens a new isolated chat for your family's candidate, scoring and entry check.
- Blinding is still your full reading with `blinding-checklist.md`. Write each blinded copy out as text and compare it with its source line by line. If the app can run code, do the comparison and the hidden-character check there; if not, mark hidden characters `[unverified]`.
- If the app can run Python, run `scripts/gate.py` there. If not, work out every total by hand, show the sums, and write "gate checked by hand" in the run log and the proposal.
- Keep the run log in this conversation, and offer the user a copy to save.
- Code jobs need a tool that can build and test. Without one, an L code job ends as a reference draft.
