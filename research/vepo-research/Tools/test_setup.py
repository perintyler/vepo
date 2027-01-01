"""Exercise the coordination protocol on disposable synthetic reports."""
import tempfile,subprocess,pathlib,shutil,json,fcntl,hashlib
P=pathlib.Path
r=P(__file__).resolve().parents[1]
c=json.loads((r/'BASELINE.json').read_text())
with tempfile.TemporaryDirectory() as t:
 p=P(t).resolve()
 (p/'Tools').mkdir(); (p/'Exchange').mkdir()
 shutil.copy(r/'Tools/exchange.py',p/'Tools');shutil.copy(r/'BASELINE.json',p)
 def run(*a,ok=True):
  v=subprocess.run(['python3.13','-B',p/'Tools/exchange.py',*a],capture_output=True,text=True)
  assert (v.returncode==0)==ok,v.stderr
  return v.stdout
 for i,(name,d) in enumerate(c['programs'].items()):
  if not d['researcher']:continue
  b=p/d['directory'];(b/'Outbox').mkdir(parents=True)
  e=b/'Experiments'/'dry';e.mkdir(parents=True)
  f=e/'REPORT.md';f.write_text(name)
  run('seal','1',name,'dry')
  run('seal','1',name,'dry',ok=False)
  if i==2:run('release','1',ok=False)
 original=f.read_bytes()
 f.write_text('changed');run('release','1',ok=False);assert not list((p/'Exchange').iterdir())
 f.write_bytes(original)
 seal=p/c['programs']['algebra']['directory']/'Outbox/round-001.json'
 raw=seal.read_bytes()
 seal.write_text('{');run('release','1',ok=False)
 assert not list((p/'Exchange').iterdir())
 seal.write_bytes(raw);run('release','1');run('check','1');run('release','1',ok=False)
 for key,val in [('round',2),('role','foundations'),('run','other'),('utc','2020-01-01T00:00:00Z')]:
  meta=json.loads(raw);meta[key]=val
  seal.write_text(json.dumps(meta));run('check','1',ok=False)
 seal.write_bytes(raw);run('check','1')
 release=p/'Exchange/round-001'
 receipt=json.loads(run('check','1','--json'))
 assert receipt=={'round':1,'released_utc':(release/'UTC').read_text().strip(),
                  'manifest_sha256':hashlib.sha256((release/'manifest.json').read_bytes()).hexdigest()}
 f.unlink();run('check','1',ok=False)
 f.write_bytes(b'changed');run('check','1',ok=False)
 f.write_bytes(original)
 utc=release/'UTC'
 marker=utc.read_bytes()
 utc.unlink();run('check','1',ok=False)
 utc.write_text('2026-12-19');run('check','1',ok=False)
 utc.write_bytes(marker)
 extra=release/'extra.md'
 extra.write_text('extra');run('check','1',ok=False);extra.unlink()
 run('check','1')
 (release/'algebra.md').write_text('changed');run('check','1',ok=False)
 assert run('check','1','--json',ok=False)==''
 print('PASS exchange early, duplicate, changed, released and tampered')
 with (r/'I - Algebra/.session.lock').open('a') as l:
  try:
   fcntl.flock(l,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:
   print('SKIP duplicate role lock (Algebra owns the lock)')
  else:
   v=subprocess.run([r/'start','algebra','--test'],capture_output=True,text=True)
   assert v.returncode and 'already open' in v.stderr
   print('PASS duplicate role lock')
