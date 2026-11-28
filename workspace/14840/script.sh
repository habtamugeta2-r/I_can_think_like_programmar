#!/usr/bin/env bash
# Starter script for challenge 14840 — O(N^2) to O(N log N) optimization. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
