#!/usr/bin/env bash
set -euo pipefail

revision=58af1d77d729302e277e034758973e42561a63f8
curl -fsSL "https://codeload.github.com/mattpocock/skills/tar.gz/$revision" |
  tar -xz -C "$RUNNER_TEMP"
source_dir="$RUNNER_TEMP/skills-$revision/skills"
mkdir -p .opencode/skills
cp -R "$source_dir"/{engineering,productivity}/*/ .opencode/skills/
echo '/.opencode/skills/' >> .git/info/exclude
for skill in triage to-spec to-tickets implement-spec tdd code-review; do
  grep -Fx "name: $skill" ".opencode/skills/$skill/SKILL.md"
done

# Preserve labels already configured by the maintainer.
labels=$(gh api --paginate "repos/$GITHUB_REPOSITORY/labels" --jq '.[].name')
for label in bug enhancement needs-triage needs-info ready-for-agent ready-for-human wontfix; do
  if ! grep -Fxq "$label" <<< "$labels"; then
    gh label create "$label" --repo "$GITHUB_REPOSITORY" ||
      gh api "repos/$GITHUB_REPOSITORY/labels/$label" --silent
  fi
done
