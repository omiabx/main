#!/bin/bash
# rangedl.sh URL START END OUT : parallel 40MB range chunks, then concatenate
URL="$1"; S=$2; E=$3; OUT="$4"; CH=40000000; d=$(mktemp -d); i=0; pids=()
for ((o=S; o<E; o+=CH)); do e=$((o+CH-1)); [ $e -ge $E ] && e=$((E-1))
  (for t in 1 2 3 4; do curl -sfL -r $o-$e "$URL" -o $d/$(printf %04d $i) && break; sleep 3; done) & pids+=($!); i=$((i+1))
  if [ ${#pids[@]} -ge 6 ]; then wait ${pids[0]}; pids=("${pids[@]:1}"); fi
done; wait; cat $d/* > "$OUT"; rm -r $d; ls -la "$OUT"
