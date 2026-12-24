# Repository harness scratch: <worktree-root>/<scratch name>, ignored by Git through its own .gitignore.
# The name comes from harness-config.py (default .tmp.agent). This file is the only place that resolves it.
# Sourced: provides scratch_name, scratch_valid and scratch_ensure.
# Executed: bash scratch.sh <worktree-root> runs scratch_ensure and prints the scratch path.

scratch_lib="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# scratch_name <worktree-root>: prints the directory name; fails with a message on stderr when the config is invalid.
scratch_name() {
    python3 "$scratch_lib/harness-config.py" scratch-name "$1"
}

# scratch_valid <worktree-root>: success only when the scratch is a real non-symlink directory, its .gitignore
# (if any) is not a symlink, nothing under it is tracked or untracked-but-visible, and new paths there are ignored.
scratch_valid() {
    local name scratch
    name=$(scratch_name "$1") && [ -n "$name" ] || return 1
    scratch="$1/$name"
    [ -d "$scratch" ] && [ ! -L "$scratch" ] && [ ! -L "$scratch/.gitignore" ] || return 1
    [ -z "$(git -C "$1" ls-files -- "$name" | head -1)" ] || return 1
    [ -z "$(git -C "$1" ls-files --others --exclude-standard -- "$name" | head -1)" ] || return 1
    git -C "$1" check-ignore -q "$name/.probe"
}

# scratch_ensure <worktree-root>: create the scratch with a self-ignoring .gitignore when needed, then validate.
scratch_ensure() {
    local name scratch
    name=$(scratch_name "$1") && [ -n "$name" ] || return 1
    scratch="$1/$name"
    [ ! -L "$scratch" ] || return 1
    mkdir -p "$scratch" || return 1
    [ ! -L "$scratch/.gitignore" ] || return 1
    [ -z "$(git -C "$1" ls-files -- "$name" | head -1)" ] || return 1
    git -C "$1" check-ignore -q "$name/.probe" || printf '*\n' > "$scratch/.gitignore" || return 1
    scratch_valid "$1"
}

# scratch_context <cwd>: the agent instruction naming the scratch of the repository holding <cwd>; nothing outside Git.
scratch_context() {
    local root name
    root=$(git -C "$1" rev-parse --show-toplevel 2>/dev/null) || return 0
    if name=$(scratch_name "$root" 2>&1); then
        printf -- '- Scratch name of `%s` = `%s`.\n' "$root" "$name"
    else
        printf -- '- Harness config is invalid: %s\n' "$name"
        printf -- '- Harness config is invalid -> Root reports it to the user and creates no harness scratch.\n'
    fi
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
    root=${1:?usage: scratch.sh <worktree-root>}
    scratch_ensure "$root" || { echo "scratch invalid: $root" >&2; exit 1; }
    echo "$root/$(scratch_name "$root")"
fi
