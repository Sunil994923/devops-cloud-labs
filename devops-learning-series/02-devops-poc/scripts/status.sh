#!/usr/bin/env bash
# status.sh - show which version runs in every environment (a mini "release dashboard").
for env in dev qa prod; do
  f="environments/${env}.env"
  [[ -f "$f" ]] || { printf "%-5s not deployed\n" "$env"; continue; }
  port="$(grep -E '^HOST_PORT=' "$f" | cut -d= -f2)"
  info="$(curl -s -m 2 "http://localhost:${port}/" || true)"
  printf "%-5s :%s  %s\n" "$env" "$port" "${info:-DOWN}"
done
