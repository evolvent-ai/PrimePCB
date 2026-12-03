#!/usr/bin/env bash
set -euo pipefail
mkdir -p /logs/verifier
# Clear prior results before the verifier imports any modules.
rm -f -- /logs/verifier/reward.txt /logs/verifier/report.json /logs/verifier/latest.json
exec python3 /tests/supervise.py --spec /tests/spec.json --input /app/design.kicad_pcb --logs /logs/verifier --timeout 14280
