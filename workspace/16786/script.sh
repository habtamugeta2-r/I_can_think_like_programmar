#!/usr/bin/env bash
# Starter script for challenge 16786 — anti-corruption layers and facades. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
