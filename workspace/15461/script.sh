#!/usr/bin/env bash
# Starter script for challenge 15461 — supply-chain attacks and typosquatting. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
