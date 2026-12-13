#!/usr/bin/env bash
# Used by the release workflow: commits what changed and pushes it as a branch for a maintainer to merge.
#   push-release-branch.sh BRANCH MESSAGE
set -euo pipefail
cd "$(dirname "$0")/.."
if git diff --quiet; then echo "nothing to change"; exit 0; fi
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git commit -qam "$2"
git push -qf origin "HEAD:refs/heads/$1"
echo "::notice::Merge the branch $1 to finish the release"
