#!/bin/bash
B=~/work/coldslot.noindex
idle(){ for i in $(seq 1 60); do c=$(ps -Ao pcpu,command | grep "[c]oldslot.noindex/vepo-src/target/release/vepo" | awk '{s+=$1} END{print s+0}'); [ "${c%.*}" -lt 5 ] && return; sleep 2; done; echo "daemon still busy: $c"; }
for r in "$@"; do idle; eval "$r"; done
