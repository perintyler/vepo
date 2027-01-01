"""Differential tests for authenticated directory edges across inputs and repositories."""
from oracle import Fixture, Stream, Path, ExitStack, canonical
import tempfile, json, sys
control, candidate = [Path(p).resolve(strict=True) for p in sys.argv[1:]]
with tempfile.TemporaryDirectory() as scratch, ExitStack() as stack:
 f=Fixture(Path(scratch),control)
 def setup(p):
  p.mkdir(exist_ok=True)
  def git(*args):return f.git('-C',str(p),*args)
  git('init','-qb','main')
  git('config','user.email','fixture@example.invalid')
  git('config','user.name','Edge test')
  (p/'src').mkdir()
  (p/'src/mod.rs').write_text('fn f() {}\n')
  git('add','src')
  return git
 main=setup(f.repo)
 sub=setup(f.repo/'dep')
 sub('commit','-qm','dependency')
 main('update-index','--add','--cacheinfo','160000',sub('rev-parse','HEAD'),'dep')
 f.write('anchor.rs','anchor')
 paths=[]
 for i in range(140):
  path='d%d/x.rs'%i
  f.write(path,'anchor')
  (f.repo/path).write_text('fn f%d() {}\n'%i)
  paths.append(path)
 main('add','anchor.rs','d[0-9]*')
 main('commit','-qm','parent')
 oid=sub('rev-parse','HEAD:src')
 assert oid==main('rev-parse','HEAD:src')
 f.vepo('init')
 f.vepo('new','base')
 pin=f.pin('base')
 streams=[stack.enter_context(Stream(x,f,x.name)) for x in (control,candidate)]
 records=[]
 def check(name,paths,expected):
  results=[]
  for s in streams:
   s.send(canonical(dict(deltas=[pin,pin],paths=paths)))
   results.append(s.response(name))
  assert results[0]==results[1],name
  rows=results[0]['report']['results']
  assert [x['status'] for x in rows]==[expected]*2,(name,rows[0].get('error'))
  records.append((name,len(paths),expected,results[0]['parses']))
 check('beyond cap',paths+paths[::-1],'clean')
 pair=['src/mod.rs','dep/src/mod.rs']
 check('identical directory ids',pair,'clean')
 for folder in ('dep','.'):
  p=f.repo/folder/'.git/objects'/oid[:2]/oid[2:]
  data=p.read_bytes()
  p.unlink()
  check(folder+' missing directory',pair,'unavailable')
  p.write_bytes(data)
  check(folder+' recovered',pair,'clean')
 for s in streams:s.finish()
 print(json.dumps(dict(pin=pin,shared_tree=oid,checks=records)))
