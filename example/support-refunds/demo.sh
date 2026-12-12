#!/usr/bin/env bash
# OSIS vertical slice: a live support agent, a change across three teams, two agents, no shared transcript.
# Run from the repository root:  bash example/support-refunds/demo.sh
set -u
cd "$(dirname "$0")"
OSIS="python3 ../../tools/osis.py"
mkdir -p out
step() { printf '\n\033[1m== %s\033[0m\n' "$1"; }
expect_exit() { if [ "$1" -ne "$2" ]; then echo "UNEXPECTED exit $1 (wanted $2)"; exit 1; fi; }

step "0. Validate every snapshot against the OSIS-0200 schema"
for s in snapshots/*.yaml; do $OSIS validate "$s"; expect_exit $? 0; done

step "1. Compose: a \$500 autonomous refund limit and model Y, against finance's refund API and the gateway quota"
$OSIS compose snapshots/1-limit-500-model-y.yaml | tee out/1-compose.txt; expect_exit "${PIPESTATUS[0]}" 2

step "2. Project: what agent A is given for its task (fresh session)"
$OSIS project snapshots/1-limit-500-model-y.yaml --task tasks/agent-a.yaml > out/2-projection-agent-a.yaml; expect_exit $? 0
echo "written out/2-projection-agent-a.yaml  (completeness: $(grep '^completeness' out/2-projection-agent-a.yaml | cut -d' ' -f2))"

step "3. Agent A records finding F-001 and drafts ChangeSet CS-17 (pre-written in findings/F-001.yaml)"
sed -n '/^summary/,/^related/p' findings/F-001.yaml

step "4. Govern: who may accept a change to the gateway quota?"
$OSIS compose snapshots/2-quota-change.yaml | sed -n '/May we ship/,/^$/p' | tee out/4-governance.txt

step "5. Impact: what do the accepted changes affect, and who must review them?"
$OSIS impact snapshots/1-limit-500-model-y.yaml snapshots/3-after-quota-and-limit.yaml | tee out/5-impact.txt; expect_exit "${PIPESTATUS[0]}" 0

step "6. Compose again: quota raised to 120,000; support keeps finance's \$100 limit; eval re-run on model Y"
$OSIS compose snapshots/3-after-quota-and-limit.yaml | tee out/6-compose.txt; expect_exit "${PIPESTATUS[0]}" 0

step "7. Project for agent B: a different agent, a new session, no transcript"
$OSIS project snapshots/3-after-quota-and-limit.yaml --task tasks/agent-b.yaml > out/7-projection-agent-b.yaml; expect_exit $? 0
sed -n '/^findings:/,/^current_evaluation:/p' out/7-projection-agent-b.yaml | head -12
echo "..."
echo "Agent B starts from F-001 and the current evaluation: contracts fit, accuracy is supported on model Y, the AI disclosure still needs review."

step "Done. Outputs are in example/support-refunds/out/"
