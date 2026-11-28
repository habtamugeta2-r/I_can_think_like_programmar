#!/usr/bin/env bash
# Starter script for challenge 14716 — resource quotas and noisy-neighbor isolation. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
