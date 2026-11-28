#!/usr/bin/env bash
# Starter script for challenge 14618 — retry storms and thundering herds. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
