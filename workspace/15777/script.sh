#!/usr/bin/env bash
# Starter script for challenge 15777 — SQL injection and parameterized queries. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
