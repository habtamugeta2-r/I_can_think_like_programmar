#!/usr/bin/env bash
# Starter script for challenge 14606 — connection and thread exhaustion. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
