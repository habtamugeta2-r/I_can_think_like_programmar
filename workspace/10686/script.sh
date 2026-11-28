#!/usr/bin/env bash
# Starter script for challenge 10686 — functions, traps, and signal handling. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
