#!/usr/bin/env bash
# Starter script for challenge 10821 — log analysis and rotation. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
