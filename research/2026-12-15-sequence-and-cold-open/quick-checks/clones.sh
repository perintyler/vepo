#!/bin/bash
cd /work/qc
{ date -u; git clone -q --filter=blob:none --bare https://github.com/vuejs/core vue.git; echo "clone rc=$?"; date -u
  python3 git_distance.py /work/qc/vue.git /work/qc/vue-distance.json; echo EXIT=$?; date -u; } > vue.log 2>&1
{ date -u; timeout 1200 git clone -q --filter=blob:none --bare https://github.com/torvalds/linux linux.git; rc=$?; echo "clone rc=$rc"; date -u
  if [ $rc = 0 ]; then python3 git_distance.py /work/qc/linux.git /work/qc/linux-distance.json; echo EXIT=$?; else echo EXIT=clone-$rc; fi; date -u; } > linux.log 2>&1
