#!/usr/bin/env bash
# Starter script for challenge 19090 — deprecation at scale without breaking consumers. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
