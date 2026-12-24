#!/bin/bash
# par.sh <shotsfile> <outdir> <jobs> names...   (env passed through)
F=$1; O=$2; J=$3; shift 3; printf "%s\n" "$@" | xargs -P $J -I{} sh -c "timeout ${TMO:-1500} node shoot.js $F#{} $O/{} 2>&1 | tail -1"
