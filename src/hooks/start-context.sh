#!/usr/bin/env bash
# SessionStart and SubagentStart hook. Usage: start-context.sh <claude|codex> <boundaries|root>
# boundaries: the agent-boundaries skill body, the plugin root and the repository's harness scratch.
# root: the orchestration glossary and load instructions, for Root only.
# Two handlers, because each harness limits the context of one handler: Claude Code to 10,000 characters,
# Codex to 2,500 tokens of about 4 bytes.
set -u

harness=$1
kind=$2
plugin_root=$CLAUDE_PLUGIN_ROOT

payload=$(cat)
field() { jq -r --arg key "$1" '.[$key] // empty' <<<"$payload"; }
event=$(field hook_event_name)
start_source=$(field source)
agent_id=$(field agent_id)

# In Claude Code, compaction of a subagent also runs SessionStart.
subagent_session=
[ "$event" = SessionStart ] && [ -n "$agent_id" ] && subagent_session=1

boundaries_context() {
    local cwd scratch
    cwd=$(field cwd)
    source "$plugin_root/scripts/scratch.sh"
    printf '%s\n' 'Follow the `agent-boundaries` skill, quoted in full:'
    awk 'f>=2{print} /^---$/{f++}' "$plugin_root/skills/agent-boundaries/SKILL.md" || return 1
    printf '\nPlugin root: %s\n' "$plugin_root"
    scratch=$(scratch_context "${cwd:-$PWD}")
    [ -z "$scratch" ] || printf '\n%s\n' "$scratch"
    if [ -n "$subagent_session" ] && [ "$start_source" = compact ]; then
        printf '\n%s\n' 'Context was compacted. Before continuing the assignment, reread in full the skills, contracts and files it names.'
    fi
}

root_context() {
    local review
    printf '%s\n\n' 'The `orchestration` skill glossary, quoted in full:'
    cat "$plugin_root/skills/orchestration/glossary.md" || return 1
    printf '\n%s\n' '- Root (the main session agent) loads the `orchestration` skill in full before any other action in the session.'
    printf '%s\n' '- Another session-start requirement to load something else first conflicts with that order -> Root completes both loads, in the order that requirement allows, before work on the user request.'
    if [ "$harness" = claude ]; then
        if review=$(python3 "$plugin_root/scripts/harness-config.py" external-review claude 2>&1); then
            [ -z "$review" ] || printf -- '- External review: %s.\n' "$review"
        else
            printf -- '- External review: none; Root reports the invalid harness config to the user: %s\n' "$review"
        fi
    fi
    if [ "$start_source" = compact ]; then
        printf '%s\n' '- Apply the `orchestration` section "What to do after compaction" before task work.'
    fi
}

case "$kind" in
    boundaries)
        context=$(boundaries_context) || exit 1
        ;;
    root)
        [ -n "$subagent_session" ] && exit 0
        context=$(root_context) || exit 1
        ;;
    *)
        echo "start-context.sh: unknown context: $kind" >&2
        exit 1
        ;;
esac

jq -n --arg event "$event" --arg context "$context" \
    '{hookSpecificOutput: {hookEventName: $event, additionalContext: $context}}'
