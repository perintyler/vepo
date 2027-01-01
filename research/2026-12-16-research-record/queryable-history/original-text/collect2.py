"""Run in a fresh qh-*.noindex on the authorized rental only, after build.sh."""
import contextlib, hashlib, json, os, sys, unittest
from pathlib import Path

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def record(file, **data):
    file.write(json.dumps(data, sort_keys=True) + "\n")
    file.flush()
    os.fsync(file.fileno())

if __name__ != '__main__' or not __debug__:
    raise SystemExit(2)
root = Path.cwd()
assert root.parent == Path.home()/'work' and root.match('qh-*.noindex')
os.environ['TMPDIR'] = str(root/'tmp')
import chain, extra
out = root/'next'

class Trial(chain.Chain, extra.Extra):
    serial = 0
    def vepo(self, *args, **kw):
        if self.fresh and args[0] in ('run','verify','queue'):
            self.serial += 1
            self.env['VEPO_SKELETON_DIR'] = str(self.home/('pool%d'%self.serial))
        if args[0]=='land':
            record(self.log, head_before=self.git(self.repo,'rev-parse','HEAD').decode().strip())
        r = super().vepo(*args, **kw)
        # Raw output allowed only for these synthetic fixtures.
        event = dict(args=args, rc=r.returncode, stdout=r.stdout.decode(), stderr=r.stderr.decode(),
                     pool=self.env['VEPO_SKELETON_DIR'])
        if args[0]=='land':
            event['head'] = self.git(self.repo,'rev-parse','HEAD').decode().strip()
        record(self.log, **event)
        return r

    def test_transition63(self): self.transition(63)
    def test_transition64(self): self.transition(64)
    def transition(self, n):
        # Retain the original fixture, replace its path oracle with path + directory ID.
        def capture(owner, script):
            script = script.replace("os.getcwd()", "[os.getcwd(),os.stat('.').st_dev,os.stat('.').st_ino]")
            r = self.vepo("run",owner,"--",sys.executable,"-I","-B","-c",script)
            return None,r.stdout
        self.check_record = capture
        self.change_base(n)

    def assertEqual(self, a, b, msg=None):
        if msg == 'path reuse not exercised':
            assert type(a) is list and type(b) is list
            self.assertEqual(a[0] != b[0], self.fresh)
            self.assertEqual(a[1:] != b[1:], self.fresh)
            return
        super().assertEqual(a,b,msg)

    def test_three_reads(self):
        self.vepo("new","a")
        self.vepo("run","a","--","sh","-c","mkdir -p dist && printf v1 > dist/out.js")
        for _ in range(3):
            self.assertEqual(self.vepo("run","a","--","cat","dist/out.js").stdout,b'v1')

    def test_queue_preserve(self):
        import slot_correctness as sc
        self.vepo("new","a")
        self.vepo("new","b")
        self.vepo("edit","a","src/version.txt","--stdin",data=b"aaaa\n")
        q=self.vepo("queue","a","--json","--",sys.executable,"-I","-B","-c",sc.WRITE,"0")
        self.assertEqual(json.loads(q.stdout)["accepted"],["a"])
        self.assert_verified("b",sc.BASE)

    def test_late(self):
        self.vepo("new","a")
        self.vepo("edit","a","src/task.txt","--stdin",data=b"ours\n")
        slot=self.checked_dir(self.vepo("run","a","--","pwd").stdout.decode().strip())
        p=slot/"src/task.txt"
        self.assertEqual(p.read_bytes(),b"ours\n")
        p.write_bytes(b"late\n")
        self.vepo("new","b")
        r=self.vepo("run","b","--","sh","-c","pwd && cat src/task.txt",code=(0,1))
        if r.returncode:
            record(self.log,before="late",after=p.read_text(),child=None)
            self.assertIn("kept for recovery",r.stderr.decode())
            self.assertEqual(r.stdout,b"")
            self.assertEqual(p.read_bytes(),b"late\n")
            return
        path, value = r.stdout.decode().splitlines()
        second=self.checked_dir(path)
        record(self.log, before="late", after=p.read_text(), child=value,
               original=slot.stat().st_ino, final=second.stat().st_ino)
        self.assertEqual(second!=slot,self.fresh)
        self.assertEqual(value,"base")
        self.assertEqual(p.read_bytes(),b"late\n")

cases = """transition63 transition64 late three_reads cache_becomes_tracked
one_shot_preserved_mtime_capture land_mutation land_clean rebase_link""".split()
harness={p.name:sha(p) for p in root.glob('*.py')}
with (out/'attempts.jsonl').open('x') as journal:
    for state in ('B','C','CO','O','MPL','MPLW'):
        Trial.binary=root/state
        spec=(out/(state+'.build')).read_text().splitlines()
        binary=sha(Trial.binary)
        assert binary in '\n'.join(spec)
        for Trial.fresh in ((False,True) if state=="MPL" else (False,)):
            for name in (cases if state.startswith("M") else ["queue_preserve"]):
                uid=state+('-new-' if Trial.fresh else '-shared-')+name
                record(journal, id=uid, phase='start', state=state, fresh=Trial.fresh,
                       case=name, tree=spec[0].split()[1], binary=binary, harness=harness,
                       environment=sha(out/'environment.txt'))
                log=out/(uid+'.log')
                with log.open('x') as f, contextlib.redirect_stdout(f), contextlib.redirect_stderr(f):
                    Trial.log=f
                    result=unittest.TestResult()
                    Trial('test_'+name).run(result)
                    for _,reason in result.errors+result.failures:
                        print(reason)
                    assert result.testsRun==1 and not result.skipped
                    status='error' if result.errors else 'fail' if result.failures else 'pass'
                assert sha(Trial.binary)==binary
                record(journal,id=uid, phase='finish', result=status, log=sha(log))
                print(uid,status,flush=True)
