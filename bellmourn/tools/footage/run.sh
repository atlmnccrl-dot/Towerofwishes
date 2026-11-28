#!/bin/bash
# Record takes on N parallel workers; a take already recorded is skipped, so the same line resumes a shoot.
#   ./run.sh <outdir> <workers> [name-prefix ...]     (no prefixes: every take, the play reel first)
cd "$(dirname "$0")"; OUT=$1; N=$2; shift 2; mkdir -p "$OUT/log"
export NODE_PATH=$(npm root -g)
node -e "const t=require('./takes.js');const p=process.argv.slice(1);const k=Object.keys(t).filter(n=>n!=='test'&&(!p.length||p.some(x=>n.startsWith(x))));const o=n=>n.startsWith('g')?0:n.startsWith('boss-')?1:n.startsWith('scene-')?3:2;k.sort((a,b)=>o(a)-o(b));console.log(k.join('\n'))" "$@" \
  | xargs -P "$N" -I{} sh -c 'timeout 21600 node rec.js "takes.js#{}" "'"$OUT"'" > "'"$OUT"'/log/{}.log" 2>&1; tail -1 "'"$OUT"'/log/{}.log"'
