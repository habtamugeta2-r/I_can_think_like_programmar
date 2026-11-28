#!/usr/bin/env bash
# Starter script for challenge 18043 — system boundaries and ownership mapping. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
