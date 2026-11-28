#!/usr/bin/env bash
# Starter script for challenge 10477 — shell quoting, globbing, and word splitting. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
