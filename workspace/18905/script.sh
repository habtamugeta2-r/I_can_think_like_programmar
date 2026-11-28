#!/usr/bin/env bash
# Starter script for challenge 18905 — regulatory and compliance-by-design. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
