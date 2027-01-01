#!/bin/bash
# Measurement 3 driver: interleave refill kinds and status modes, one sample per call.
cd ~/work/probes; rm -f ~/work/m.noindex/p3/out/m3.txt
for r in 1 2 3 4 5 6 7; do
  for km in clonefile:default clonefile:minimal cpcp:default cpcp:minimal; do
    k=${km%:*}; m=${km#*:}; python3 m3_spare.py run $k $m 1 $k-$m-r$r
  done
  if [ $r -le 3 ]; then python3 m3_spare.py run cpc default 1 cpc-default-r$r; python3 m3_spare.py run cpc minimal 1 cpc-minimal-r$r; fi
done
echo ALLDONE
