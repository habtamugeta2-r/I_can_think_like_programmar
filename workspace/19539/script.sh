#!/usr/bin/env bash
# Starter script for challenge 19539 — security architecture for zero trust. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
