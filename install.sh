#!/usr/bin/env bash
# Builds the orch plugin and installs it for the current user in Claude Code and Codex, whichever are on PATH.
# Usage: install.sh               install; run it again after changing src/ or pulling, to update
#        install.sh --uninstall   remove everything it installed
#
# Claude Code reads the package in place from this repository, so keep the repository where it is.
# Installed from another folder before: run install.sh --uninstall first, Codex refuses a second source.
# Codex gets a copy, and its agents go to $CODEX_HOME/agents, because a Codex plugin cannot register agents:
# every orch-*.toml there belongs to this script. The settings in ~/.config/orch are never touched.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

codex_home="${CODEX_HOME:-$HOME/.codex}"
codex_agents="$codex_home/agents"

has() {
    command -v "$1" >/dev/null
}

install_claude() {
    claude plugin marketplace add "$PWD"
    claude plugin install orch@orch
}

uninstall_claude() {
    local plugins marketplaces
    plugins=$(claude plugin list --json)
    marketplaces=$(claude plugin marketplace list --json)
    if jq -e 'any(.[]; .id == "orch@orch" and .scope == "user")' <<<"$plugins" >/dev/null; then
        claude plugin uninstall orch@orch
    fi
    if jq -e 'any(.[]; .name == "orch")' <<<"$marketplaces" >/dev/null; then
        claude plugin marketplace remove orch
    fi
}

install_codex() {
    codex plugin marketplace add "$PWD"
    codex plugin add orch@orch
    mkdir -p "$codex_agents"
    rm -f "$codex_agents"/orch-*.toml
    cp plugins/codex/orch/agents/orch-*.toml "$codex_agents/"
}

uninstall_codex() {
    codex plugin remove orch@orch
    # Not from "marketplace list": it fails when any configured marketplace is broken.
    if grep -qs '^\[marketplaces\.orch\]' "$codex_home/config.toml"; then
        codex plugin marketplace remove orch
    fi
    rm -f "$codex_agents"/orch-*.toml
}

case "$*" in
    "") action=install ;;
    --uninstall) action=uninstall ;;
    *)
        echo "Usage: install.sh [--uninstall]" >&2
        exit 2
        ;;
esac

for tool in git python3 jq; do
    has "$tool" || { echo "install: $tool is required" >&2; exit 1; }
done
if ! has claude && ! has codex; then
    echo "install: neither claude nor codex is on PATH" >&2
    exit 1
fi

if [ "$action" = install ]; then
    python3 tools/build.py
fi
for harness in claude codex; do
    if has "$harness"; then
        echo "== $harness: $action"
        "${action}_$harness"
    else
        echo "== $harness: not on PATH, skipped"
    fi
done

echo
echo "Done. Restart the sessions already open: they may mix the old rules with the new ones."
if [ "$action" = install ] && has codex; then
    echo "Codex runs the plugin's hooks only after you trust them, and again after an update that changes any plugin file."
    echo "Until then sessions start without the harness rules, and codex exec does so without a warning."
    echo "Start codex now: at \"Hooks need review\" review them and choose \"Trust all and continue\", or use /hooks."
fi
