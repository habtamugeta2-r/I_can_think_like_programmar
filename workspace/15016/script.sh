#!/usr/bin/env bash
# Starter script for challenge 15016 — file upload validation and malware scanning. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
