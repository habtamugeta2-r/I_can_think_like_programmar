#!/usr/bin/env bash
# Starter script for challenge 19130 — auditability and provenance for regulated data. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
