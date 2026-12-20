#!/usr/bin/env bash
# Chaîne complète pour un scénario : voix -> rendu -> montage -> contrôle qualité. Reprend là où elle s'est arrêtée.
# Usage : ./produire.sh scenarios/ID.json   (variables : W=540 SPP=8)
set -euo pipefail
S="$1"; ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$S"); D="rendus/$ID"
mkdir -p "$D"
python3 -m cubik.audio "$S" "$D"
python3 -m cubik.rendu "$S" "$D/images" --timing "$D/timing.json"
python3 -m cubik.montage "$S" "$D"
python3 -m cubik.qc "$S" "$D"
