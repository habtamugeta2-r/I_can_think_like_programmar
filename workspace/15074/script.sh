#!/usr/bin/env bash
# Starter script for challenge 15074 — incident forensics and log integrity. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
