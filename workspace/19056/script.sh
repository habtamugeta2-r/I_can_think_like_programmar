#!/usr/bin/env bash
# Starter script for challenge 19056 — chaos and resilience at global scale. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
