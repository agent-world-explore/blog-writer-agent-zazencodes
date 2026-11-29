# Project agent instructions

Read [CLAUDE.md](CLAUDE.md) for this repository's development conventions.

When the user asks to run or interact with the software factory, read
[the factory workflow](.claude/skills/factory/SKILL.md) and follow it using
the capabilities available in the current Codex session. The role instructions
are in `.claude/agents/`.

## Setup and validation

Create a virtual environment with `python3 -m venv .venv`, install dependencies
with `.venv/bin/python -m pip install -r requirements.txt`, and copy
`.env.example` to `.env` when configuring the application. See
[CONTRIBUTING.md](CONTRIBUTING.md) for model setup. The application is a CLI;
there is no application development server. For a trusted checkout, run `bash factory/checks.sh` with Python 3.14.4. The factory gate reads the hosted result for the PR.

## Software factory

In Codex, invoke `$factory run` to process open issues labeled `factory`, or
`$factory run <issue-number>` for one issue. The pipeline uses a separate
worktree and PR per issue and may merge approved PRs. Runtime state is in
`factory/jobs/`; only `factory/bin/job` changes job state. For the dashboard,
run `cd factory && python3 -m http.server --bind 127.0.0.1` and open
`http://localhost:8000/dashboard.html`. Exclude `.worktrees/` from tools that
scan the repository without respecting `.gitignore`.
