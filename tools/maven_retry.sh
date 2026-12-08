#!/usr/bin/env bash
# Retry only transient Maven repository throttling/availability failures.
set -uo pipefail
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
for delay in 15 30 60 120 0; do
  mvn "$@" 2>&1 | tee "$log"
  status=${PIPESTATUS[0]}
  if [ "$status" -eq 0 ]; then exit 0; fi
  if [ "$delay" -eq 0 ]; then exit "$status"; fi
  if ! grep -Eiq 'status code: (429|502|503|504)|Too Many Requests|Connection reset|Read timed out|Connect timed out' "$log"; then
    exit "$status"
  fi
  echo "Transient Maven repository failure; retrying in ${delay}s."
  sleep "$delay"
  # Force Maven to retry previously failed artifact resolution.
  set -- -U "$@"
done
