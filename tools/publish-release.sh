#!/usr/bin/env bash
# Publishes the release of one pushed tag vX.Y.Z. Usage: publish-release.sh <tag>
# First the versioned packages go to branch release of remote origin, then the GitHub release announces them.
# Run it on the tagged commit after tools/check.py. A rerun of the same tag completes an interrupted publication.
# Needs git, python3, jq and an authenticated gh; the clone must hold the whole history.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

fail() {
    echo "release: $1" >&2
    exit 1
}

# Prints the commit that a ref of origin points at.
fetch_commit() {
    # Joined by &&, because set -e does not reach into $(...).
    git fetch --quiet --no-tags origin "$1" &&
        git rev-parse --verify "FETCH_HEAD^{commit}"
}

number='(0|[1-9][0-9]*)'
tag_form="^v$number[.]$number[.]$number\$"

[ $# = 1 ] || fail "usage: publish-release.sh <tag>"
tag=$1
[[ $tag =~ $tag_form ]] || fail "tag $tag does not have the form vX.Y.Z"
version=${tag#v}

commit=$(fetch_commit "refs/tags/$tag")
[ "$(git rev-parse HEAD)" = "$commit" ] || fail "the checked out commit is not the one of tag $tag"
main=$(fetch_commit refs/heads/master)
git merge-base --is-ancestor "$commit" "$main" || fail "the commit of tag $tag is not in master"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Each answer is assigned before it is tested, so that a failed command stops the script instead of reading as "missing".
branch=""
branch_version=""
listed=$(git ls-remote origin refs/heads/release)
if [ -n "$listed" ]; then
    branch=$(fetch_commit refs/heads/release)
    branch_version=$(git show "$branch:plugins/claude/orch/.claude-plugin/plugin.json" | jq -r '.version // empty')
fi
published=$(gh api --paginate "repos/{owner}/{repo}/releases?per_page=100" |
    jq -r --arg form "$tag_form" '.[] | select(.draft | not) | .tag_name | select(test($form)) | ltrimstr("v")' |
    sort -V)
last_published=$(tail -n 1 <<<"$published")

newest=$(printf '%s\n' "$branch_version" "$last_published" "$version" | sort -V | tail -n 1)
[ "$newest" = "$version" ] || fail "version $version is lower than the previous release $newest"

mkdir "$work/source" "$work/packages"
git archive "$commit" | tar -x -C "$work/source"
python3 "$work/source/tools/build.py" --version "$version" "$work/packages"
export GIT_INDEX_FILE="$work/index"
git_dir=$(git rev-parse --absolute-git-dir)
git -C "$work/packages" --git-dir="$git_dir" --work-tree=. add --force .
tree=$(git write-tree)
unset GIT_INDEX_FILE

branch_tree=""
if [ -n "$branch" ]; then
    branch_tree=$(git rev-parse "$branch^{tree}")
fi
if [ "$version" = "$branch_version" ] && [ "$tree" != "$branch_tree" ]; then
    fail "branch release holds version $version with other content; tag a new version"
fi

announce=true
if grep -qxF "$version" <<<"$published"; then
    announce=false
else
    commits=$commit
    if [ -n "$last_published" ]; then
        last_commit=$(fetch_commit "refs/tags/v$last_published")
        commits="$last_commit..$commit"
    fi
    git log --format='- %s (%h)' "$commits" >"$work/notes.md"
    archive="$work/orch-$version.tar.gz"
    git archive --format=tar.gz --prefix="orch-$version/" --output="$archive" "$tree"
fi

if [ "$tree" = "$branch_tree" ]; then
    echo "release: branch release already holds $version"
else
    parent=()
    if [ -n "$branch" ]; then
        parent=(-p "$branch")
    fi
    packages=$(git commit-tree "$tree" "${parent[@]}" -m "Release $version" -m "Built from $commit")
    git push --quiet origin "$packages:refs/heads/release"
    echo "release: branch release now holds $version"
fi

if [ "$announce" = true ]; then
    # With an archive gh publishes the release only after the upload.
    gh release create "$tag" "$archive" --verify-tag --latest --title "$tag" --notes-file "$work/notes.md"
else
    echo "release: GitHub release $tag is already published"
fi
