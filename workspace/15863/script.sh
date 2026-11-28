#!/usr/bin/env bash
# Starter script for challenge 15863 — XSS: stored, reflected, and DOM-based. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
