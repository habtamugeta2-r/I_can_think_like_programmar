#!/usr/bin/env bash
# Starter script for challenge 18095 — migration strategy across many services. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
