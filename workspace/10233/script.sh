#!/usr/bin/env bash
# Starter script for challenge 10233 — idempotent deployment scripts. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
