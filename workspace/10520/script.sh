#!/usr/bin/env bash
# Starter script for challenge 10520 — xargs and parallel command execution. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
