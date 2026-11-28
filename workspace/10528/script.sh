#!/usr/bin/env bash
# Starter script for challenge 10528 — runbooks and incident automation. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
