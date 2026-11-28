#!/usr/bin/env bash
# Starter script for challenge 10055 — disk, memory, and I/O diagnostics. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
