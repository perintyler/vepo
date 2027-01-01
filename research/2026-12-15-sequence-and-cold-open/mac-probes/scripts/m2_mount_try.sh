#!/bin/bash
# Measurement 2, part 1: can an ordinary user mount a localhost NFSv3 export (nfsserve mirrorfs) without sudo?
# Every step that could hang runs under a python timeout. Usage: m2_mount_try.sh
B=~/work/m.noindex/nfs
SRV=$B/nfsserve/target/release/examples/mirrorfs
EXP=$B/export; MNT=$B/mnt
to() { python3 -c 'import subprocess,sys
try:
    r=subprocess.run(sys.argv[2:],timeout=float(sys.argv[1])); sys.exit(r.returncode)
except subprocess.TimeoutExpired:
    print("TIMEOUT after",sys.argv[1],"s"); sys.exit(124)' "$@"; }
echo "whoami=$(whoami) uid=$(id -u) groups=$(id -Gn)"
sw_vers -productVersion
mkdir -p $EXP $MNT; echo hello > $EXP/hello.txt; mkdir -p $EXP/sub; echo x > $EXP/sub/x.txt
ls -ld $MNT
pkill -f "$SRV" 2>/dev/null; sleep 0.5
nohup $SRV $EXP > $B/server.log 2>&1 &
SPID=$!; sleep 1
echo "server pid=$SPID alive=$(kill -0 $SPID 2>/dev/null && echo yes || echo no)"
lsof -nP -iTCP:11111 -sTCP:LISTEN | tail -1
echo "== attempt A: mount_nfs, README options"
to 30 /sbin/mount_nfs -o nolocks,vers=3,tcp,rsize=131072,actimeo=120,port=11111,mountport=11111 localhost:/ $MNT; echo "rc=$?"
mount | grep -F "$MNT"
if mount | grep -qF "$MNT"; then
  echo "== mounted; listing"
  to 10 ls -la $MNT; to 10 cat $MNT/hello.txt; to 10 cat $MNT/sub/x.txt
  echo "== write test"; to 10 sh -c "echo written > $MNT/new.txt"; echo "rc=$?"; cat $EXP/new.txt
else
  echo "== attempt B: mount -t nfs"
  to 30 /sbin/mount -t nfs -o nolocks,vers=3,tcp,port=11111,mountport=11111 localhost:/ $MNT; echo "rc=$?"
  mount | grep -F "$MNT"
  echo "== attempt C: 127.0.0.1 instead of localhost"
  to 30 /sbin/mount_nfs -o nolocks,vers=3,tcp,port=11111,mountport=11111 127.0.0.1:/ $MNT; echo "rc=$?"
  mount | grep -F "$MNT"
fi
echo "== unmount"
if mount | grep -qF "$MNT"; then to 20 /sbin/umount $MNT; echo "umount rc=$?"; mount | grep -qF "$MNT" && { to 20 /sbin/umount -f $MNT; echo "umount -f rc=$?"; }; fi
mount | grep -F "$MNT" || echo "not mounted"
kill $SPID; sleep 0.5; kill -0 $SPID 2>/dev/null && echo "server still alive" || echo "server stopped"
echo "== server log (tail)"; tail -20 $B/server.log
