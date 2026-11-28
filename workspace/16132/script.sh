#!/usr/bin/env bash
# Starter script for challenge 16132 — shadow traffic and dual-write verification. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
