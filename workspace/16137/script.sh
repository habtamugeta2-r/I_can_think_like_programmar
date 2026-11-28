#!/usr/bin/env bash
# Starter script for challenge 16137 — characterization tests for legacy behavior. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
