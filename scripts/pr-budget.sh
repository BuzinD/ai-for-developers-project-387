#!/usr/bin/env bash
set -euo pipefail

# Count the current attempt too, even if the runs API still shows the
# previous attempt. Refuse incomplete history instead of assuming zero.
jq -er --arg name "agent-pr-$1" --argjson id "$2" --argjson attempt "$3" '
  .[0].total_count as $total |
  [.[].workflow_runs[]] | unique_by(.id) |
  if length != $total then error("incomplete Actions history") else . end |
  map(select(.display_title == $name and (.event == "issue_comment" or .event == "pull_request_review_comment"))) |
  if any(.[]; .id == $id) then . else error("current command missing") end |
  # Later commands cannot displace an earlier first attempt. A re-run,
  # however, happens now and must include commands created in between.
  map(select($attempt > 1 or .id <= $id)) |
  map(if (.run_attempt | type) != "number" or .run_attempt < 1 then error("missing attempt")
      elif .id == $id then ([.run_attempt, $attempt] | max) else .run_attempt end) |
  if add > 3 then "limit_exhausted" else "allowed" end
'
