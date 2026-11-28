#!/usr/bin/env bash
# Starter script for challenge 10655 — process inspection: ps, top, lsof. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
