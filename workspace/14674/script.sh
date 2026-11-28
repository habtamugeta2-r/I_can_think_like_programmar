#!/usr/bin/env bash
# Starter script for challenge 14674 — profiling: flame graphs and hot paths. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
