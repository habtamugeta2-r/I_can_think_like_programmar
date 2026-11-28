#!/usr/bin/env bash
# Starter script for challenge 10159 — text encoding, BOM, and line endings. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
