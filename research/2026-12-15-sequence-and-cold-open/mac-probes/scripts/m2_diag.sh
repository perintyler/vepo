#!/bin/bash
# Measurement 2 diagnosis: which operations through a user loopback NFS mount fail, and does TCC log a denial?
B=~/work/m.noindex/nfs
SRV=$B/nfsserve/target/release/examples/mirrorfs
EXP=$B/export; MNT=$B/mnt
to() { python3 -c 'import subprocess,sys
try:
    r=subprocess.run(sys.argv[2:],timeout=float(sys.argv[1])); sys.exit(r.returncode)
except subprocess.TimeoutExpired:
    print("TIMEOUT after",sys.argv[1],"s"); sys.exit(124)' "$@"; }
pkill -f "$SRV" 2>/dev/null; sleep 0.5
nohup $SRV $EXP > $B/server2.log 2>&1 &
SPID=$!; sleep 1
T0=$(date "+%Y-%m-%d %H:%M:%S")
to 30 /sbin/mount_nfs -o nolocks,vers=3,tcp,port=11111,mountport=11111 localhost:/ $MNT; echo "mount rc=$?"
mount | grep -F "$MNT"
echo "== stat mountpoint";  to 10 stat -f "%N %Su %Sp" $MNT; echo rc=$?
echo "== stat file";        to 10 stat -f "%N %z %Sp" $MNT/hello.txt; echo rc=$?
echo "== readdir (ls)";     to 10 ls $MNT; echo rc=$?
echo "== open+read (cat)";  to 10 cat $MNT/hello.txt; echo rc=$?
echo "== python open";      to 10 python3 -c "print(open('$MNT/hello.txt').read())" 2>&1 | tail -1
echo "== python listdir";   to 10 python3 -c "import os; print(os.listdir('$MNT'))" 2>&1 | tail -1
echo "== cd + ls ."; ( cd $MNT 2>&1 && ls . ) ; echo rc=$?
echo "== NFS ops the server received:"
grep -oE "nfsproc3_[a-z]+|mountproc3_[a-z]+" $B/server2.log | sort | uniq -c
sleep 1
echo "== TCC/sandbox log lines since $T0"
/usr/bin/log show --start "$T0" --style compact --predicate 'subsystem == "com.apple.TCC" OR process == "tccd" OR eventMessage CONTAINS[c] "NetworkVolumes" OR (process == "kernel" AND eventMessage CONTAINS[c] "nfs")' 2>&1 | grep -v "^Timestamp" | grep -iE "networkvolume|deny|denied|nfs|auth|sshd|bash|cat|ls" | head -40
echo "== responsible process chain"; ps -o pid,ppid,comm -p $$ -p $PPID
/usr/bin/log show --start "$T0" --style compact --predicate 'process == "tccd"' 2>&1 | head -30
echo "== unmount"
to 20 /sbin/umount $MNT; echo "umount rc=$?"
mount | grep -qF "$MNT" && { to 20 /sbin/umount -f $MNT; echo "umount -f rc=$?"; }
mount | grep -F "$MNT" || echo "not mounted"
kill $SPID; sleep 0.5; kill -0 $SPID 2>/dev/null && echo "server still alive" || echo "server stopped"
