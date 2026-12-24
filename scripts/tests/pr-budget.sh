#!/usr/bin/env bash
set -euo pipefail

# gh api --paginate --slurp returns an array of pages. Cancelled and timed
# out executions still count. A different PR and ignored comments do not.
history='[
  {"total_count":4,"workflow_runs":[
    {"id":25,"display_title":"agent-pr-7","run_attempt":1,"event":"pull_request_review_comment"},
    {"id":24,"display_title":"ignored","run_attempt":6,"event":"issue_comment"}]},
  {"total_count":4,"workflow_runs":[
    {"id":23,"display_title":"agent-pr-8","run_attempt":3,"event":"issue_comment"},
    {"id":22,"display_title":"agent-pr-7","run_attempt":2,"event":"issue_comment","conclusion":"timed_out"}]}
]'
check_budget() {
  local expected=$1 actual
  actual=$(bash scripts/pr-budget.sh "$2" "$3" "$4" <<< "$5")
  [[ "$actual" == "$expected" ]] || { echo "expected $expected, got $actual"; exit 1; }
  printf 'PR #%s, run %s, attempt %s => %s\n' "$2" "$3" "$4" "$actual"
}

check_budget allowed 7 25 1 "$history"
check_budget limit_exhausted 7 25 2 "$history"
check_budget allowed 8 23 3 "$history"
cancelled=$(jq '.[0].workflow_runs += [{"id":26,"display_title":"agent-pr-7","run_attempt":1,"event":"issue_comment","conclusion":"cancelled"}] | .[].total_count = 5' <<< "$history")
check_budget limit_exhausted 7 26 1 "$cancelled"

for incomplete in '[]' "$(jq '.[0:1]' <<< "$history")" "$(jq '.[1].workflow_runs[1].run_attempt = null' <<< "$history")"; do
  if bash scripts/pr-budget.sh 7 25 1 <<< "$incomplete" 2>/dev/null; then
    echo "Missing history must fail closed"
    exit 1
  fi
done
# A queued fourth command must not take away the third command's slot.
check_budget allowed 7 25 1 "$cancelled"
