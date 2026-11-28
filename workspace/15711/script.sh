#!/usr/bin/env bash
# Starter script for challenge 15711 — secure code review checklists. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
