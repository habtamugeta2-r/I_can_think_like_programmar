#!/usr/bin/env bash
# Starter script for challenge 16148 — canary analysis and automated rollback. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
