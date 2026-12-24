#!/usr/bin/env bash
# SessionStart hook of the main session. Usage: start-updates.sh <claude|codex> <messages|request>
# messages: what the user must know about the plugin itself, as a systemMessage; nothing when there is nothing to tell.
# In Codex, messages also brings the plugin's agents up to date and tells about that.
# request: the daily question for the latest release, in the background, because messages must not wait for the network.
# A failure here never fails the start.
set -u

harness=$1
kind=$2
scripts=$CLAUDE_PLUGIN_ROOT/scripts

agent_id=$(jq -r '.agent_id // empty')
[ -z "$agent_id" ] || exit 0

case "$kind" in
    messages)
        notice=$(python3 "$scripts/update-check.py" notice "$harness")
        agents=
        [ "$harness" != codex ] || agents=$(python3 "$scripts/sync-codex-agents.py" 2>&1)
        jq -n --arg notice "$notice" --arg agents "$agents" \
            '[$notice, $agents | select(. != "")] | select(. != []) | {systemMessage: join("\n")}'
        ;;
    request)
        python3 "$scripts/update-check.py" request
        ;;
esac
exit 0
