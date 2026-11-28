#!/usr/bin/env bash
# Starter script for challenge 16865 — contract tests between old and new systems. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
