#!/usr/bin/env bash
# Starter script for challenge 10930 — atomic file operations and locking. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
