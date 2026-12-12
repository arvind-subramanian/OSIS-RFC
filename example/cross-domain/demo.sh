#!/usr/bin/env bash
# OSIS cross-domain demonstration: one core, three reference evaluators, four engineering domains.
# Run from the repository root:  bash example/cross-domain/demo.sh
# Every snapshot is extracted from a conformance fixture; the expected verdicts are pinned there.
set -u
cd "$(dirname "$0")"
OSIS="python3 ../../tools/osis.py"
step() { printf '\n\033[1m== %s\033[0m\n' "$1"; }
run() { $OSIS compose "snapshots/$1.yaml"; local rc=$?; [ "$rc" -eq "$2" ] || { echo "UNEXPECTED exit $rc (wanted $2)"; exit 1; }; }

step "Geospatial 1. Flood platform on the 2019 terrain model (spatial + scalar + evidence)"
run flood-1-dtm-2019 0
step "Geospatial 2. An agent proposes the finer 2026 lidar model"
run flood-2-lidar-2026 2
step "Geospatial 3. A vendor accuracy property, admitted only through an explicit, lossy mapping"
run flood-3-mapped-vendor-accuracy 0
step "Manufacturing 1. Assembly line baseline"
run line-1-baseline 0
step "Manufacturing 2. An agent speeds up the robot cell (candidate evaluation)"
run line-2-agent-speedup 2
step "Cross-domain 1. Cloud inspection: fast, but the OT zone denies egress"
run line-3-cloud-vision 2
step "Cross-domain 2. Edge inspection: secure and resourced, but over the line budget"
run line-4-edge-vision 2
step "Held-out (payments) 1. Retry path"
run payments-1-retry 2
step "Held-out (payments) 2. Idempotent retries"
run payments-2-idempotent 0
printf '\nAll nine verdicts matched.\n'
