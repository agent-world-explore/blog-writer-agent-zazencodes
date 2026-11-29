#!/usr/bin/env bash
# Run from the job worktree using its own dependency requirements.
set -euo pipefail

check_env="$(mktemp -d "${TMPDIR:-/tmp}/blog-factory-checks.XXXXXX")"
trap 'rm -rf "$check_env"' EXIT
python3 -m venv "$check_env"
"$check_env/bin/python" -m pip install --disable-pip-version-check -r requirements.txt
"$check_env/bin/python" -m pytest -m 'not slow'
