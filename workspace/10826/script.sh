#!/usr/bin/env bash
# Starter script for challenge 10826 — grep, awk, sed, and cut/join pipelines. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
