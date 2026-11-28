#!/usr/bin/env bash
# Starter script for challenge 19174 — global-scale consistency and availability trade-offs. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
