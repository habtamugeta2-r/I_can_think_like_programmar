#!/usr/bin/env bash
# Starter script for challenge 18280 — make-or-break architectural bets. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
