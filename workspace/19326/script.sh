#!/usr/bin/env bash
# Starter script for challenge 19326 — large-scale data migration with zero downtime. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
