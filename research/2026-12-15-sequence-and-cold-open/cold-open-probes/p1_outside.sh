#!/bin/bash
# Probe 1 visibility: run from a shell OUTSIDE the namespace. Arg: sample dir with holder.pid
S=$1; PID=$(cat $S/holder.pid); R=/proc/$PID/root$S/mnt
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
t() { local n=$1; shift; local a=$EPOCHREALTIME; "$@" >/dev/null 2>/tmp/p1o.err; local rc=$?; local b=$EPOCHREALTIME; echo "$n $(ms $a $b) rc=$rc $(head -c 200 /tmp/p1o.err | tr '\n' ' ')"; }
echo "holder pid=$PID userns=$(readlink /proc/$PID/ns/user) mine=$(readlink /proc/$$/ns/user)"
echo "outside_plain_path_entries $(ls $S/mnt | wc -l)"
echo "proc_root_entries $(ls $R | wc -l)"
t ls_root ls $R
t cat_file cat $R/lib/crc/gen_crc64table.c
echo "sees_ns_write $(cat $R/lib/vepo_probe_new.txt 2>&1)"
t find_all find $R -type f
echo "find_count $(find $R -type f | wc -l)"
t rg_lib rg -c EXPORT_SYMBOL $R/lib/
t gcc_abs gcc -O2 -o /tmp/p1o_gen $R/lib/crc/gen_crc64table.c
t gcc_cd bash -c "cd $R && gcc -O2 -o gen_out2 lib/crc/gen_crc64table.c && ./gen_out2"
echo "pwd_after_cd $(cd $R && pwd -P)  /bin/pwd: $(cd $R && /bin/pwd 2>&1)"
echo "realpath $(realpath $R 2>&1)"
t write_outside bash -c "echo fromoutside > $R/lib/outside_write.txt"
echo "upper_has_outside_write $(ls $S/upper/lib/ 2>&1 | tr '\n' ' ')"
t git_status_C git -C $R status --porcelain
echo "git_status_C_out $(git -C $R status --porcelain 2>&1 | head -5 | tr '\n' ';')"
t git_status_cd bash -c "cd $R && git status --porcelain"
echo "git_toplevel $(git -C $R rev-parse --show-toplevel 2>&1)"
t git_diff git -C $R diff --stat
t git_add git -C $R add lib/vepo_probe_new.txt
echo "git_status_after_add $(git -C $R status --porcelain 2>&1 | head -5 | tr '\n' ';')"
t make_help make -C $R help
t nsenter_ls nsenter -U -m --preserve-credentials -t $PID ls $S/mnt
t nsenter_git nsenter -U -m --preserve-credentials -t $PID git -C $S/mnt status --porcelain
