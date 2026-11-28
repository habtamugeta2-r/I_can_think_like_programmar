#!/usr/bin/env bash
# Starter script for challenge 15325 — fuzzing and property-based security tests. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
