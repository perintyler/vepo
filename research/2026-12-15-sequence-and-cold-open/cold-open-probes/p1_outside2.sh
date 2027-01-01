#!/bin/bash
# Probe 1 visibility follow-ups: workarounds and the AppArmor default.
S=$1; PID=$(cat $S/holder.pid); R=/proc/$PID/root$S/mnt; A=/work/linux/.git/worktrees/p1-hold-a
echo "--- git with explicit GIT_DIR/GIT_WORK_TREE from outside"
( time GIT_DIR=$A GIT_WORK_TREE=$R git status --porcelain ) 2>&1 | head -8
echo "--- git from cwd inside, explicit GIT_DIR only"
( cd $R && GIT_DIR=$A git status --porcelain 2>&1 | head -5 )
echo "--- python getcwd / open relative"
( cd $R && python3 -c 'import os;print(os.getcwd()); print(len(open("Makefile").read())); print(os.path.exists(os.getcwd()+"/Makefile"))' )
echo "--- make from cwd (no -C)"
( cd $R && make help 2>&1 | head -3 )
echo "--- restore apparmor restriction (sudo) and retry outside access + nsenter + fresh unshare"
sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=1
ls $R | wc -l
nsenter -U -m --preserve-credentials -t $PID git -C $S/mnt status --porcelain 2>&1 | head -3; echo "nsenter rc=$?"
unshare -Um --map-user=$(id -u) --map-group=$(id -g) --keep-caps true; echo "fresh unshare rc=$?"
echo "--- per-binary AppArmor profile (needs sudo once to install)"
cp /usr/bin/unshare /work/probes/vepo-userns-helper
cat > /tmp/vepo-probe-profile <<P
abi <abi/4.0>,
include <tunables/global>
profile vepo-probe-userns /work/probes/vepo-userns-helper flags=(unconfined) {
  userns,
}
P
sudo apparmor_parser -r /tmp/vepo-probe-profile; echo "parser rc=$?"
mkdir -p /work/p1/aa/u /work/p1/aa/w /work/p1/aa/m
/work/probes/vepo-userns-helper -Um --map-user=$(id -u) --map-group=$(id -g) --keep-caps sh -c "mount -t overlay overlay -o lowerdir=/work/seed,upperdir=/work/p1/aa/u,workdir=/work/p1/aa/w /work/p1/aa/m && ls /work/p1/aa/m | wc -l && git --version"; echo "profiled helper rc=$?"
sudo apparmor_parser -R /tmp/vepo-probe-profile; echo "profile removed rc=$?"
sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
