#!/usr/bin/env bash
set -eu
: "${CLIPRELAY_API_KEY:?Set CLIPRELAY_API_KEY}"
base=https://cliprelayai.com/v1
case "${1:-}" in
  kling)
    path=video/generations
    body='{"model":"kling-4.0","prompt":"A crane rises over a harbor","duration":5,"resolution":"720p"}' ;;
  wan)
    path=video/generations
    body='{"model":"wan-3.0","prompt":"A crane rises over a harbor","duration":5,"resolution":"480p"}' ;;
  image)
    path=images/generations
    body='{"model":"nano-banana-pro","prompt":"Watercolor harbor","size":"1:1","resolution":"2K","n":1}' ;;
  poll)
    [[ ${2:-} =~ ^[a-zA-Z0-9_:-]+$ ]] || { echo 'Expected a task ID' >&2; exit 2; }
    path="tasks/$2" ;;
  *) echo 'Usage: bash curl/start.sh kling|wan|image|poll TASK_ID' >&2; exit 2 ;;
esac
set --
if [[ $path != tasks/* ]]; then
  set -- -H 'Content-Type: application/json' --data "$body"
fi
curl -q -sS --fail-with-body --max-time 300 \
  -H "Authorization: Bearer $CLIPRELAY_API_KEY" "$@" "$base/$path"
