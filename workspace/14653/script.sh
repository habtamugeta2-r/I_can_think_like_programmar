#!/usr/bin/env bash
# Starter script for challenge 14653 — incident response and blameless postmortems. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
