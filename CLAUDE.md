# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`split-bill`: terminal app in Python (standard library only, no dependencies) that splits a bill among several people. Original spec: `Docs/0_prompt_original.txt`.

The repo is also a sample of a Claude Code agent team (course material in `Docs/`): the app is small on purpose; the subagents in `.claude/agents/` are the other half of the project.

## Commands

```bash
python -m split_bill 60 Ana Luis Marta          # run the CLI (prints "Ana: 20,00 €" per line)
python -m unittest                              # all tests (must pass before finishing)
python -m unittest tests.test_core              # one module
python -m unittest tests.test_core.SplitTests.test_single_person   # one test
```

Developed on Windows with Python 3.14.6: the command is `python` (or `py`). Do not use `python3` on Windows: it is usually a Microsoft Store alias that does not run Python ("no se encontró Python"). On Linux/macOS use `python3` if `python` does not exist. No linter or build step.

## Rules

Project rules live in `AGENTS.md` (shared with other AI tools) and are imported here. Edit them there, not in this file. Claude Code reads `AGENTS.md` on its own only when the project has no CLAUDE.md; since this project has one, keep this import:

@AGENTS.md

`git commit` and `git push` are also denied in `.claude/settings.json`.

## Architecture

- `split_bill/core.py`: pure logic. `parse_amount` (accepts `,` or `.` decimals, max 2, raises `ValueError` with a Spanish message) → `split(total, people)` → `format_euros` (`"12,50 €"`). `split` gives leftover cents one each to the first people in the list, so shares always sum exactly to the total; it rejects negative totals, empty and duplicate names.
- `split_bill/cli.py`: `main(argv)` takes args without the program name and returns an exit code (0 ok, 2 usage/validation error to stderr). `__main__.py` just calls `sys.exit(main())`.
- `tests/`: one file per module. `test_cli.py` calls `main()` with redirected stdout/stderr, and also runs the package as a subprocess.

## Agent team (`.claude/agents/`)

- `orchestrator` (opus): main agent, run with `claude --agent orchestrator`. Plans and delegates to `Explore`, `implementer`, `tester`, `reviewer`; has no Edit/Write/Bash.
- `implementer` (sonnet): makes scoped code changes and runs tests.
- `tester` (haiku): writes/runs unittest tests. A `PreToolUse` hook (`.claude/hooks/tests_only.py`) blocks Edit/Write outside `tests/`, and `.claude/hooks/tests_only_bash.py` blocks any Bash command other than `python -m unittest [simple args]`. Both block with exit code 2 and fail closed (any error → exit 2, since other non-zero codes don't block). The hook command uses `python` (Windows); on systems without it, use `python3`.
- `reviewer` (sonnet, effort high, read-only): its Bash is limited by `.claude/hooks/reviewer_bash.py` to `git status|diff|log|show` (no `--output`/`--ext-diff`) and `python -m unittest`, so it reviews the actual diff (including deletions) and runs tests itself. The diff is relative to the last commit, so it needs a baseline commit made by the user. Returns "LISTO" / "HAY QUE CAMBIAR" plus findings by severity, focused on cent-exact totals and edge inputs.

Agent frontmatter hooks only run after accepting the trust dialog for this folder (trusting a parent folder is not enough, and `claude -p` never runs them). Without it, the agents still run but their hooks are skipped silently (only a debug-log entry), so tester/reviewer restrictions become prompt-only.

Agent prompts are in Spanish; keep that when editing them. They reference the rules in `AGENTS.md` (loaded through this file).

## Secrets (note for future work)

The app has no secrets today and there is no `.env`. If a feature ever needs one (API key, token, password):

- Do not store it in the project (no `.env` or config file in the repo). Read it from an OS environment variable or a secret manager outside the repo.
- Reason: the `Read(./.env)` deny rules in `.claude/settings.json` only block Claude's file tools (Read, Grep, Glob), not Bash. `cat .env` or `python -c "open('.env')..."` still work for the `implementer`, `Explore` and the main session (the `tester` and `reviewer` are covered by their Bash hooks). Claude Code's OS-level sandbox, which would close this, is not available on native Windows.
- If a secret file in the project becomes unavoidable, revisit this: at minimum add a project-wide `PreToolUse` Bash hook in `.claude/settings.json` that blocks commands mentioning `.env` (same fail-closed pattern as the existing hooks). It stops accidents, not deliberate bypasses.
