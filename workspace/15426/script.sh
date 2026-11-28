#!/usr/bin/env bash
# Starter script for challenge 15426 — authorization: RBAC, ABAC, and least privilege. Intentionally broken.
set -euo pipefail
# TODO: implement correctly. BUG: unquoted expansion.
for f in $*; do echo $f; done
