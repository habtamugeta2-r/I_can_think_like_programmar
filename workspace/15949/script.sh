#!/usr/bin/env bash
# Starter script for challenge 15949 — CSRF, CORS, and cookie security. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
