#!/usr/bin/env bash
# Starter script for challenge 14007 — alerting thresholds and on-call runbooks. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
