#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
owner=dharamdeep
repo=$owner/automation-genesis
login=$(gh api user --jq .login)
[[ "${login,,}" == "$owner" ]] || { echo 'Wrong account. Stopping.'; exit 1; }
if gh repo view "$repo" --json url,description,isEmpty; then
  echo 'Repository exists. Inspect it before any changes.'
  exit 1
fi
# Creation must succeed. Never push into a pre-existing remote.
gh repo create "$repo" --public --description "Governed automation generation for synthetic enterprise support"
gh auth setup-git
git push "https://github.com/$repo.git" HEAD:refs/heads/main
gh api --method POST "repos/$repo/pages" -f build_type=workflow || gh api "repos/$repo/pages" --jq .build_type
gh workflow run pages.yml --repo "$repo" --ref main
sleep 8
run=$(gh run list -R "$repo" --event workflow_dispatch --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$run" -R "$repo" --exit-status
curl -fsSL "https://github.com/$repo" -o /dev/null
curl -fsSL https://dharamdeep.github.io/automation-genesis/ | grep 'Automation Genesis'
