#!/usr/bin/env bash
# Starter script for challenge 15942 — deserialization and prototype pollution. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
