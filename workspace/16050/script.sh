#!/usr/bin/env bash
# Starter script for challenge 16050 — observability during migration. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
