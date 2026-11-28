#!/usr/bin/env bash
# Starter script for challenge 15573 — rate limiting and credential stuffing. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
