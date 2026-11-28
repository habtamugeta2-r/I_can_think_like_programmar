#!/usr/bin/env bash
# Starter script for challenge 18720 — requirements discovery under ambiguity. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
