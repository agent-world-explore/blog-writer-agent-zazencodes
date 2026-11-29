#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
check_env="$(mktemp -d "${TMPDIR:-/tmp}/blog-factory-checks.XXXXXX")"
trap 'rm -rf "$check_env"' EXIT
python3 -m venv "$check_env"
"$check_env/bin/python" -m pip install --disable-pip-version-check \
  --require-hashes --only-binary=:all: -r factory/requirements-ci.txt
"$check_env/bin/python" -m pytest -m 'not slow'
