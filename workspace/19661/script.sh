#!/usr/bin/env bash
# Starter script for challenge 19661 — failure recovery and catastrophic-loss planning. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
