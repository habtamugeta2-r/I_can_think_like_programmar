#!/usr/bin/env bash
# Starter script for challenge 10125 — environment isolation and virtualenvs. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
