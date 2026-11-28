#!/usr/bin/env bash
# Starter script for challenge 14273 — chaos engineering and game days. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
