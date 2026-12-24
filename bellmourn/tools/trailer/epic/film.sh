#!/bin/bash
# film.sh <outdir> <jobs> <margin s> : films every window of use.json (SMALL/EVERY pass through); FROM is kept in from.txt
O=$1; J=$2; M=$3; mkdir -p $O; python3 - "$M" "${ONLY:-}" <<'PY' > $O/list.txt
import json, sys, math
m = float(sys.argv[1]); only = sys.argv[2].split()
for k, (a, b) in json.load(open('use.json')).items():
    if only and k not in only: continue
    f = max(0, math.floor((a - m) * 60) / 60); print(k, round(f, 4), round(b + m + 0.05, 4))
PY
xargs -P $J -L 1 sh -c 'mkdir -p '$O'/$0; FROM=$1 TO=$2 timeout 550 node shoot.js shots.js#$0 '$O'/$0 2>&1 | tail -1; echo $1 > '$O'/$0/from.txt' < $O/list.txt
