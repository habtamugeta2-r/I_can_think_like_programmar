#!/usr/bin/env bash
# Starter script for challenge 18902 — failure-mode analysis at organizational scale. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
