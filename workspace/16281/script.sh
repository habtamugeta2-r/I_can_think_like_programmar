#!/usr/bin/env bash
# Starter script for challenge 16281 — modular monoliths and internal APIs. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
