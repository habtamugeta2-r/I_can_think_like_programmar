#!/usr/bin/env bash
# Starter script for challenge 10096 — backup and restore automation. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
