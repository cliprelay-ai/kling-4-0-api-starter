#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export CLIPRELAY_API_KEY=mock
curl() {
  [[ "$*" == *"Authorization: Bearer mock"* ]] || return 1
  printf '%s\n' "$@"
}
export -f curl
for pair in kling:kling-4.0 wan:wan-3.0 image:nano-banana-pro; do
  args=$(bash start.sh "${pair%:*}")
  [[ "$args" == *--data*"${pair#*:}"*"/generations" ]]
done
args=$(bash start.sh poll task_1)
[[ "$args" != *--data* && "$args" == */tasks/task_1 ]]
if bash start.sh poll ../invalid 2>/dev/null; then exit 1; fi
echo '5 shell cases passed'
