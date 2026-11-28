#!/usr/bin/env bash
# Starter script for challenge 14949 — memory leaks: detection and root-cause analysis. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
