#!/usr/bin/env bash
# Starter script for challenge 16190 — performance regression detection. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
