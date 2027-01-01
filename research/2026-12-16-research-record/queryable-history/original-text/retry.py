"""Only W refused launch. Test whether one retry suffices on a new fixture.
The original fixture is gone. Repeat its prefix and require the same refusal.
"""
from pathlib import Path
import os, hashlib, json, unittest
root=Path.cwd()
assert __debug__ and root.parent==Path.home()/'work' and root.match('qh-*.noindex')
os.environ['TMPDIR']=str(root/'tmp')
from slot_correctness import SlotCorrectness

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class Retry(SlotCorrectness):
    binary=root/'MPLW'
    def test_retry(self):
        self.vepo("new","a")
        self.vepo("edit","a","src/task.txt","--stdin",data=b"ours\n")
        old=self.checked_dir(self.vepo("run","a","--","pwd").stdout.decode().strip())
        p=old/"src/task.txt"
        self.assertEqual(p.read_bytes(),b"ours\n")
        p.write_bytes(b"late\n")
        self.vepo("new","b")
        for i in (1,2):
            run=self.vepo("run","b","--","sh","-c","pwd && cat src/task.txt",code=(0,1))
            print(json.dumps(dict(attempt=i,old=str(old),inode=old.stat().st_ino,
                after=p.read_text(),rc=run.returncode,child=run.stdout.decode(),err=run.stderr.decode())),flush=True)
            self.assertEqual(p.read_bytes(),b"late\n")
            if i==1:
                self.assertEqual(run.returncode,1)
                self.assertIn("kept for recovery",run.stderr.decode())
                self.assertEqual(run.stdout,b'')
            else:
                self.assertEqual(run.returncode,0)
                path,value=run.stdout.decode().splitlines()
                new=self.checked_dir(path)
                self.assertNotEqual(new,old)
                self.assertNotEqual(new.stat().st_ino,old.stat().st_ino)
                self.assertEqual(value,'base')

print(json.dumps({p:sha(p) for p in ('MPLW','retry.py','slot_correctness.py','next/environment.txt','next/MPLW.build')}),flush=True)
result=unittest.TestResult()
Retry('test_retry').run(result)
for _,reason in result.errors+result.failures:
    print(reason)
print('pass' if result.wasSuccessful() else 'fail')
