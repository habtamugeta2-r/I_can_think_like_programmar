#!/usr/bin/env bash
# Starter script for challenge 16052 — feature flags and progressive rollouts. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
