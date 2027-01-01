set -uxo pipefail
date -u
hostname
ls -l /dev/fuse
ps -u proof -o pid,ppid,state,comm
grep -E 'fuse|vepo' /proc/self/mountinfo || echo "no matching mounts"
find /home/proof /tmp -type d -name pnpm-runs -print -exec ls -la '{}' ';' 2>/dev/null
cd ~/repo
git rev-parse HEAD
git status --porcelain
git status --porcelain | diff -u ../evidence/before -
echo status_rc=$?
sha256sum -c --quiet ../evidence/hashes
echo hashcheck_rc=$?
git apply --reverse --check ../wave.patch
echo reverse_rc=$?
sha256sum target/debug/vepo
date -u
python3 -IB - <<'PY'
import sqlite3
from pathlib import Path
for db in sorted(Path.home().glob('*/.vepo/vepo.db')):
 with sqlite3.connect('file:'+str(db)+'?mode=ro',uri=True) as c:
    print(db,c.execute('select count(*) from pinned_gc_roots').fetchone(),list((db.parent/'pnpm-runs').glob('*')))
PY
find /home/proof -name .git -prune -print
