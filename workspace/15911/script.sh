#!/usr/bin/env bash
# Starter script for challenge 15911 — input validation and injection defenses. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
