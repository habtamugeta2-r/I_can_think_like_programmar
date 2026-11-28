#!/usr/bin/env bash
# Starter script for challenge 15364 — dependency vulnerabilities and SBOMs. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
