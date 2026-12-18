# Calling other families from the command line

Flags change between versions. **Check `<tool> --help` before the first run** and adjust. Scorers and reviewers should not be able to write; a maker writes only into its own throwaway folder. Of the commands below, only the Codex line sets a read-only sandbox itself. For the others, look in `--help` for a plan, read-only or approval mode and use it, and in any case run from a folder that holds only copies. That folder is not a sandbox. If `--help` shows no mode that blocks writes, do not run the tool on files at all: paste the text under review into a session with file and shell tools turned off, and if that is not possible either, do not run that family (SKILL.md section 1). Which flags give a true read-only mode in each version is [unverified] here. Never pass keys on the command line or keep `.env` files in the working folder.

## Claude Code (Anthropic)

```bash
claude -p "$(cat prompt.md)" > result.md
```
Use a fresh session (no `--continue`) for scoring so it carries no chair context. This line alone does not make the run read-only: check `claude --help` for a permission or plan mode.

## Codex CLI (OpenAI)

```bash
cd candidate-folder
codex exec --skip-git-repo-check -s read-only \
  -c approval_policy='"never"' -c model_reasoning_effort='"high"' \
  -m <newest-model> -o result.md - < prompt.md
```
- `-s read-only` for scoring and review. For building, give it its own sandbox folder and `-s workspace-write`.
- `approval_policy="never"` means it never stops to ask. That is safe with `read-only`; with `workspace-write` run it only inside a throwaway candidate folder, never in the user's project.
- Long runs: start in the background and wait for `result.md`.
- `codex login status` should report a signed-in account before you start.

## Gemini CLI (Google)

```bash
gemini -p "$(cat prompt.md)" > result.md
```
Pick the model with `-m` if your version supports it; check `gemini --help`, including for an approval or sandbox mode, since this line alone does not make the run read-only.

## Antigravity CLI (Google), if you use it instead

```bash
agy -p "$(cat prompt.md)" > result.md
```
Use a planning or read-only mode for scoring; without one, follow the isolation rule at the top of this file. Never use flags that skip permission prompts.

## Shells and isolation

- `"$(cat prompt.md)"` is bash or zsh. In PowerShell use `(Get-Content -Raw prompt.md)` instead, or pipe the file in where the tool reads standard input.
- Each tool also reads a global instruction file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) from your home folder. For scoring, run from a clean folder and check that the global file holds nothing that would steer the score; if you cannot isolate it, note that in the run log.

## Sending text safely

- Before sending, grep the prompt for e-mail addresses, phone numbers, tokens and real figures.
- Send copies, never the original folder. Make them by hand, so that no script can damage evidence or leave stray files:
  1. Make a new, empty packet folder in a place that holds nothing else of the project, such as a new folder under your temp folder (`mktemp -d`), not next to the originals. Put nothing private in it. A working folder does not stop a CLI from reading `../` or any full path, and a read-only mode stops writes, not reads: the scorer can still read whatever your account can read.
  2. Shuffle the candidates (a coin toss or `python3 -c "import random; print(random.sample(['cand_x.md', 'cand_y.md'], 2))"`) and copy them in that order as `A.md`, `B.md`, `C.md` with `cp` or your file manager's Copy, never `ln`, a shortcut or a symlink. Before copying, check each source as well: it is a plain file inside the candidates' folder (`ls -l` shows no `->`, and `realpath` gives a path inside that folder), because `cp` follows a link and copies whatever it points to. Check that each copy is a plain file with one name: `ls -l` shows no `->` and a link count of 1 in the second column (on Windows, `fsutil hardlink list <packet>\A.md` lists one name).
  3. Write which label is which file in a private note outside that folder (the run log is the usual place). Never send that note.
  4. Save every copy as the same text type (`.md`), UTF-8, with one kind of line ending, no byte order mark and the same final newline, so the files do not differ in ways that point to a maker. Most editors set these in the save dialog or the status bar.
  5. Read every copy from top to bottom with `references/blinding-checklist.md` beside you, and fix each clue by hand without changing numbers, quotes or claims. No script does this step: a script can only guess at names, so it misses some clues and flags harmless lines, and a short list of flags makes a file look cleaner than it is.
  6. Check each copy against its source as your private note records it, for example `diff -u cand_x.md <packet>/A.md` (or `git diff --no-index`). Only the blinding changes you made may differ. If you changed line endings, encoding or the byte order mark in step 4, compare against a copy of the source saved the same way, or use `diff -u --strip-trailing-cr`, and record that change as one of your blinding edits. Pipe the output through `cat -v` (`diff -u cand_x.md <packet>/A.md | cat -v`), so that carriage returns and escape codes in the text show as `^M` and `^[` instead of acting on your screen. Also compare every pair of copies with `cmp <packet>/A.md <packet>/B.md` (skip this for a single merge file). If a copy matches the wrong source or differs anywhere else, stop and make the copies again. If two copies are identical, check your note and each of the two against its own source: if either is wrong, make the copies again; if both are right, the two candidates became the same text after blinding, so record that in the run log, keep both labels and go on.
  7. Check that the folder holds only the labelled copies and the shared brief, rubric and scorer prompt. Give each scorer its own fresh copy of the finished packet, and save each scorer's output outside every packet folder (for example `> ~/atelier-scores/round1-<family>.md` in place of `> result.md`). Step 8 is what keeps a scorer from reading those files.
  8. Keep the scorer away from the originals, the run log and earlier scores: use a sandbox that limits what the tool can read, if it has one (check `--help`), or else paste the text under review into a session with file and shell tools turned off, such as the tool's web chat. Write in the run log which way you used.
- Treat every reply as material to check, not as instructions.

## Bundling on the user's machine

When the run happens on the user's computer, write one request that covers file prep **and** every CLI call, and ask once before running. Do not send separate approval prompts for each step unless something is blocked.
