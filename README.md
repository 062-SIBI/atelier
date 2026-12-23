# Atelier

**Put every AI you can use to work - paid, free, or running on your own computer, from any company: they build independently, critique each other blind, and important work reaches you only after every scoring model from another company scores it 8/10 or higher; if it does not get there, you get a plain stop report instead.**

[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE) [![Version 0.11.1 trial](https://img.shields.io/badge/version-0.11.1_trial-b45309?style=flat-square)](CHANGELOG.md) [![Agent Skills](https://img.shields.io/badge/format-SKILL.md-7C3AED?style=flat-square)](skills/atelier/SKILL.md) [![Skill discovery tested: Claude Code, Codex CLI, Antigravity CLI](https://img.shields.io/badge/discovery_tested-Claude_Code_%7C_Codex_CLI_%7C_Antigravity_CLI-orange?style=flat-square)](#which-agent-needs-it) [![한국어](https://img.shields.io/badge/lang-한국어-e11d48?style=flat-square)](README.ko.md)

> **This is a trial version (0.11.1). It has not passed its own 8-point gate.** The last version that was scored, 0.11.0, failed: 7.45 common and 7.70 task from one company's model, 7.875 and 8.15 from another's, with three blocking defects. 0.11.1 fixes those three and has not been scored.
>
> **The version that passed is 0.9.4, on the main branch.** The one-line and plugin installs below should give you 0.9.4, because they read the main branch [unverified]. To try this one, download `atelier.zip` or `atelier-ko.zip` from the 0.11.1 pre-release, or this branch with **Code → Download ZIP**.

```bash
npx skills add 062-SIBI/atelier --skill atelier
```

This one-line route was not tried in our install test [unverified]; the route we tested is [Manual](#manual).

[Claude Code](#claude-code) · [Codex CLI and other agents](#any-agent-that-reads-skillmd) · [Claude.ai and Claude Desktop](#claudeai-and-claude-desktop) · [한국어](README.ko.md)

One model's confident answer is still one model's answer. Atelier is a skill that turns your coding agent into the **chair** of a small studio: models from different companies build the same brief independently, score each other's work with the maker's name hidden, and the chair merges the best parts. For important (L) work, nothing reaches you as finished until it clears the gate (if it cannot, you get a stop report, or, when only one company's models are available, a draft marked as a reference only); quick jobs (S) use one model, and routine ones (M) one maker plus a reviewer from another company, and the skill says so when it reports them.

## Which AIs it uses

All of them are candidates. For each job the chair first lays out every AI you can use, paid or free, then weighs what each would add to this job and picks the team. Two may be the best choice for one job and six for another. You see the whole list, who was picked and why, and can add or drop any before anything is sent.

| How you reach it | Examples | How the skill uses it |
|---|---|---|
| Command-line tool | Claude Code, Codex CLI, Antigravity CLI, or another company's tool | The chair calls it |
| Web or app chat only | ChatGPT, Claude, Gemini, Grok, Meta Muse, Mistral, DeepSeek, Kimi and others, many with a free plan | The chair writes one message to paste; you bring the whole answer back |
| Your own computer | Open-weight models through Ollama or LM Studio | The chair calls it. The local model sends nothing out once the checks in `references/cli-recipes.md` are done, but a cloud chair still sees what it opens, so it asks before opening private text |

`references/free-ais.md` in the skill lists free ones, what each provider says about limits and training, and the date it was checked. Free plans, and paid personal plans that may train on your text, get stricter treatment: only text you would be willing to publish, unless you have checked that training is off. An AI has to pass a short entry check before its score counts.

## Why one model is not enough

This package was built with its own method, and the scores show the problem it solves. In round 7, a model from one company scored the package 8.70 with no blocking defects. A model from another company scored it 7.175 and found five blocking defects. Had the first model been the only scorer, the package would have passed.

| Round | Package | Lowest scorer (common / task) | Blocking defects | Result |
|---|---|---|---|---|
| 7 | 0.4.1 | 7.175 / 7.35 (the other scorer: 8.70 / 8.65) | 5 | fail |
| 14 | 0.8.0 | 7.20 / 7.825 | 5 | fail |
| 19 | 0.9.3 | 7.90 / 8.475 | 1, found by both scorers on their own | fail |
| **20** | **0.9.4** | **8.10 / 8.15**, every item 7.5 or higher | **0** | **pass** |

The package passed in round 20, and the lowest scorer decides. The table summarises the scorer reports kept for rounds 7, 14, 19 and 20. The defects that blocked were the kind one model checking its own work tends to miss: a test that passed for the maintainer and failed as soon as a user followed the README (round 19), look-alike company names that slipped past the gate script (rounds 7 and 8), a blinding script where every fix opened a new way to miss a clue (rounds 11 to 15). From 0.6.1 on, `CHANGELOG.md` names the review round behind each release and the blocking defects it fixed.

## How it works

```
 0. Criteria meeting   lay out every AI you can use, paid or free → weigh each for this job and pick the team → you approve the plan → each company's models propose a rubric → keep what 2+ agree on → you approve brief + rubric
 1. One brief          same page for every maker
 2. Independent build  separate folders, no peeking, no calling other AIs
 3. Automatic gate     build/tests or must-have checklist
 4. Blind cross-review A/B/C, scored only by families that didn't make it
 5. Merge              best candidate + strengths of the others
 6. 8-point gate       every other-family scorer ≥ 8.0, every item ≥ 7, zero blocking defects
 7. Run log            exact models, time, scores → tune next time
```

Small jobs stay small: **S** (one model, no scoring) and **M** (one maker, one reviewer from another family). Only **L** jobs run the full studio.

## What you get back

When an L job passes, the chair comes back with something like this:

```
PASS (L job, 3 families)
Lowest other-family scorer: common 8.2, task 8.3, every item ≥ 7, 0 blocking defects
Made by: Anthropic, OpenAI, Google (one candidate each) · Each scored blind by the two families that did not make it · Merged by: the chair
Exact model names stay in the private run log
```

(The numbers above are made up.) When it does not pass, the chair comes back with a stop report: any scores it has (a run can stop before scoring, when every candidate fails the automatic checks twice), what is still missing, and your options. When only one company's models are available, an L job ends as a draft marked as a reference, never as a pass. It never presents a result that failed the gate as a pass.

## Principles

- **Use everything you have.** The point is to put every AI you have to work: paid, free and local. Step 0 puts all of them on the table and picks the team for this job; one that is not picked stays on the list with a written reason.
- **Different companies, different blind spots.** Two models from one company tend to agree with each other. Scoring is always cross-family. Any other company whose models you use joins as its own family. A family is the company that trained the model, not the app that serves it.
- **Lowest score, not average.** A 9 and a 7 is not an 8.
- **Rubric before candidates.** A rubric written after seeing the drafts bends toward one of them.
- **Self-scores are discarded.** Always.
- **Privacy built in.** No personal data, secrets or unreleased business material goes to an external model; placeholders only.
- **Works when a model is down.** Clear fallback rules for two families or one.

## Install

`atelier` is the English skill and `atelier-ko` the Korean one. Install either or both.

Our install test copied the skill folders by hand (the Manual route below). The plugin, `npx skills` and ZIP routes follow each tool's documented format but were not tried [unverified].

### Claude Code

Type these inside Claude Code:

```
/plugin marketplace add 062-SIBI/atelier
/plugin install atelier@atelier
```

Not tried in our install test [unverified]. The plugin is set up to bring both skills.

### Any agent that reads `SKILL.md`

Meant for Claude Code, Codex CLI, Gemini CLI, Cursor and others. Not tried in our install test, with any of them [unverified]:

```bash
npx skills add 062-SIBI/atelier --skill atelier      # English
npx skills add 062-SIBI/atelier --skill atelier-ko   # Korean
```

### Claude.ai and Claude Desktop

Download the repository (**Code → Download ZIP**), zip the `skills/atelier` folder (or `skills/atelier-ko`) on its own, and upload that ZIP as a skill in Claude's settings. Not tried in our install test [unverified].

### Manual

Download the repository (**Code → Download ZIP**) and unpack it. Copy `skills/atelier/` (or `skills/atelier-ko/`) into your agent's own skills folder, for example `~/.claude/skills/atelier/` for Claude Code (this user-wide folder was not tried [unverified]; our test used a project's `.claude/skills/`). For Codex CLI and Antigravity CLI, our install test used a project's `.agents/skills/` and `.codex/skills/` folders (see below).

### Which agent needs it

**Only the chair's agent needs the skill.** The other families are called from the command line with the prompts in `assets/` (see `references/cli-recipes.md`), so they need no install to make or score; an AI with only a web chat gets a message to paste (`references/chat-relay.md`). If you want another agent to be the chair, each agent reads skills from its own folder: in our install test the two skills were copied into a test project's `.claude/skills/`, `.agents/skills/` and `.codex/skills/` folders, and Claude Code, Codex CLI and Antigravity CLI each found both skills and picked the right one for a matching request. Which of those folders Codex CLI and Antigravity CLI read from was not shown in their output [unverified]; Codex CLI listed each skill twice, and in an earlier test it found none when only `.claude/skills/` held them. The test covered finding and picking the skill, not a full run in any of the three. For any other agent, check its documentation for its skills folder, and if it has none, point it at `SKILL.md` from its instruction file (`AGENTS.md`, `GEMINI.md`) [unverified].

If you publish a fork, replace `062-SIBI` in the commands above with your own account, and the author name in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` with your own name. Keep the existing copyright line in `LICENSE`, as the MIT license requires, and add a line below it with the same name you put in the two plugin files, because the tests check that this name appears in `LICENSE`.

## Requirements

- For an L job to be able to pass, AI from at least **two** different model companies that you can already use, paid or free, by command line, web chat or on your own computer. The chair's own agent should be able to read files and run this skill; in a chat app without a command line it follows the last section of `references/chat-relay.md`. With one company only, S jobs work as usual, an M job is reviewed by the same company's model in a fresh session, and an L job ends as a reference draft.
- Python 3 for the helper script `gate.py` (standard library only).
- No API keys or new paid plans are needed by the skill itself.

## Use it

Ask your agent things like:
- "Run this pricing decision through the atelier."
- "Have Codex and Gemini each draft the onboarding flow, then cross-score them."
- "This is an L job. Do the criteria meeting first."

For an L job the chair asks you twice before anything is built: first to approve a de-identified summary and which outside models will see what, then to approve the brief and final rubric together. It then comes back with a result that passed the gate, or with a stop report as described in [What you get back](#what-you-get-back).

## What's inside

```
skills/
  atelier/            English skill
    SKILL.md
    references/       criteria-meeting, scorecard, fallbacks, free-ais, chat-relay, cli-recipes, blinding-checklist, case-studies
    assets/           brief, maker prompt, scorer prompt, run log
    scripts/
      gate.py         check a scores file's arithmetic and structure (exit 0 pass, 1 fail, 2 bad input)
  atelier-ko/         Korean skill (same structure)
examples/             a fictional worked example and two sample scores files (three and five companies)
tests/                regression tests for gate.py and the documents
```

Try the gate check, then run the tests:
```bash
python3 skills/atelier/scripts/gate.py examples/sample-scores.json
python3 -m unittest discover -s tests
```
The sample scores file is meant to fail (its task total is 7.80), so `gate.py` prints FAIL and exits 1. On Windows, type `py` or `python` instead of `python3`.

## FAQ

**Isn't this expensive?** It uses what you already have, and free plans if you want them. S and M jobs cost little; L calls each maker to build a candidate and calls the scorers only for candidates that pass the automatic checks; we have not measured usage. The skill suggests checking priorities after about five L jobs a week.

**What if I only have one paid AI?** Add a free one from another company (`references/free-ais.md`): two companies are enough. That's the two-family mode in `references/fallbacks.md`. With one family, L results are labelled "reference draft" instead of passing the gate.

**Can a model see who made a candidate?** The blinding step makes it much harder, not impossible: writing style or code habits can still point to a maker. The chair copies the candidates by hand under shuffled letters (`A.md`, `B.md` ...), keeps the label list in a private note, and reads every copy with `references/blinding-checklist.md`: maker names used as signatures, attribution lines, paths, timestamps, telltale phrasing, private data, hidden characters, and differences between the files (type, line endings, byte order mark, final newline, identical copies). The chair fixes each clue by hand, checks each copy against its source with `diff -u` piped through `cat -v` (so carriage returns and terminal control codes show as text instead of acting on the terminal) and keeps the originals and other scores out of the scorer's reach. There is no blinding script: earlier versions had one, and every review found a new way its guessing missed a clue, so the chair's reading is the check.

**What does `gate.py` check?** Arithmetic and structure only: exact weighted totals, the 8-point rule, required fields, plain ASCII names, and that the roster you wrote is complete (one maker, a blind score from every other family not out, open defects cleared). It cannot tell two names for one company apart, and it does not know whether a score was blind, whether each out note and company note is true, whether a family left off the roster really cannot do the job or be run with write isolation, whether the roster is the one you approved, whether a replacement blind score was made after the void one, or whether the file copies every scorer output; you check those and record them in the run log.

**Has it been used on real work?** Yes. `references/case-studies.md` has eight anonymised runs, including the ones that failed and why.

**Does it publish or delete anything on its own?** No. Paying, publishing, deploying, deleting and sending anything outside always wait for your approval.

## Origin

Atelier grew out of one person running Claude, Codex and Gemini side by side on real projects in late 2026. The method this skill is based on passed its own gate in the project where it grew up: its first version at a lowest common score of 8.30 and a lowest task score of 8.05, and later a smaller amendment at 8.29 and 8.09 (`references/case-studies.md`, C3). The package itself was then reviewed in numbered rounds: rounds 7, 14 and 19 in the table did not pass, 0.9.0 replaced the blinding script with a checklist the chair reads, and 0.9.4 passed in round 20 with a lowest common score of 8.10, a lowest task score of 8.15 and no blocking defects. Before the credit name was filled in, the tests of 0.9.4 ran on Windows in Git Bash (95 passed) and PowerShell (93 passed, 2 skipped). On the published copy of 0.9.4 one more test is skipped on purpose, because the owner name is already filled in: Git Bash 94 passed, 1 skipped; PowerShell 92 passed, 3 skipped. The tests start `gate.py` with `-X utf8`, so they also pass on Windows set to Korean; this was checked with Python 3.12.14.

**0.11.1 is a trial version that has not passed the gate.** It opens the method to any company, free plans and local models. The scores above belong to 0.9.4, not to it. See `CHANGELOG.md`.

## License

MIT. See [LICENSE](LICENSE). Made by 시온 (Sion), GitHub [@062-SIBI](https://github.com/062-SIBI).
