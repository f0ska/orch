#!/usr/bin/env bash
# Commits the generated packages to branch release of remote origin. Usage: publish-release.sh <source-commit>
# A commit that is no longer the head of main publishes nothing, so rerunning an old workflow cannot restore old packages.
# Run after tools/check.py, which builds and checks the packages. Branch release holds only generated files.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

main=$(git ls-remote origin refs/heads/main | cut -f1)
if [ "$1" != "$main" ]; then
    echo "release: $1 is not the head of main, nothing published"
    exit 0
fi

GIT_INDEX_FILE=$(mktemp -u)
export GIT_INDEX_FILE
trap 'rm -f "$GIT_INDEX_FILE"' EXIT
git add --force plugins .claude-plugin .agents
tree=$(git write-tree)

parent=()
if [ -n "$(git ls-remote --heads origin refs/heads/release)" ]; then
    git fetch --quiet origin refs/heads/release
    head=$(git rev-parse FETCH_HEAD)
    if [ "$(git rev-parse "$head^{tree}")" = "$tree" ]; then
        echo "release: unchanged"
        exit 0
    fi
    parent=(-p "$head")
fi
commit=$(git commit-tree "$tree" "${parent[@]}" -m "Build $1")
git push --quiet origin "$commit:refs/heads/release"
echo "release: $commit"
