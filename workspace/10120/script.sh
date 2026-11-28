#!/usr/bin/env bash
# Starter script for challenge 10120 — pipes, redirection, and exit codes. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
