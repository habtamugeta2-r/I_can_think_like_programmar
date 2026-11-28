#!/usr/bin/env bash
# Starter script for challenge 15435 — secret management and vaulting. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
