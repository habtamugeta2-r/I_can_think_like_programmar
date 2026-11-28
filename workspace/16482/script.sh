#!/usr/bin/env bash
# Starter script for challenge 16482 — rollback strategies and kill switches. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
