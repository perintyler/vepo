"""Replay on a disposable repository. No owner refs, hooks or global Git config."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
binary = str(Path(sys.argv[1] if len(sys.argv)>1 else shutil.which('vepo')).resolve())
with tempfile.TemporaryDirectory(prefix='alg-witness-') as temp:
    root = Path(temp)
    env = dict(PATH=os.environ['PATH'], HOME=temp, GIT_CONFIG_NOSYSTEM='1', LC_ALL='C',
               GIT_AUTHOR_DATE='2026-01-01T00:00:00Z', GIT_COMMITTER_DATE='2026-01-01T00:00:00Z')
    def run(*args, data=''):
        p = subprocess.run(args, input=data, env=env, cwd=temp, text=True, capture_output=True)
        if p.returncode:
            raise RuntimeError(args,p.returncode,p.stderr,p.stdout)
        return p.stdout
    def v(*a,**k): return run(binary,*a,**k)
    def git(*a): return run('git',*a)
    git('init','-q','--template=','--object-format=sha1')
    (root/'vepo.toml').write_text('merge_fallback = "off"\n')
    (root/'f.txt').write_text('0\n')
    def obj(x,y): return f'const s={{x:{x},y:{y}}};\n'
    (root/'s.ts').write_text(obj(0,0))
    git('add','.')
    git('-c','user.name=fixture','-c','user.email=a@example.invalid','commit','-qm','base')
    v('init')
    print(v('--version').strip(),git('rev-parse','HEAD').strip(),flush=True)
    def read(d,p): return json.loads(v('read',d,p,'--json'))
    def edit(d,p,data):
        v('edit',d,p,'--stdin','--expected-delta-id',read(d,p)['delta_id'],data=data)
    def observe(d,p):
        o=read(d,p)
        print(d,o['delta_id'],repr(o['content']),v('conflicts',d,'--json').strip(),flush=True)
        return o['content'],json.loads(v('conflicts',d,'--json'))
    def join(d,p,*args):
        v('compose',*args,'--as',d)
        return observe(d,p)
    p='f.txt'
    for d in ['A','B']:
        v('new',d,'--author',d)
        edit(d,p,'1\n')
        observe(d,p)
    v('fork','A','C')
    edit('C',p,'0\n')
    observe('C',p)
    a,b,c,e,f=[join(n,p,*args) for n,args in [('AB','AB'),('BC','BC'),('Left',['AB','C']),('Right',['A','BC']),('Flat','ABC')]]
    print('clean',a,b,c,e,f)
    p='s.ts'
    v('new','T')
    for d,body in [('L',obj(1,0)),('R',obj(0,1))]:
        v('fork','T',d)
        edit(d,p,body)
        observe(d,p)
    plain=join('plain',p,'L','R')
    dup=join('dup',p,'L','R','L')
    v('fork','L','L2')
    edit('L2',p,obj(2,0))
    observe('L2',p)
    plain2=join('plain2',p,'L2','R')
    anc=join('anc',p,'L2','R','L')
    assert plain==(obj(1,1),[]) and plain2==(obj(2,1),[])
    for body,conflicts in [dup,anc]:
        assert body==obj(0,0) and len(conflicts)==1 and len(conflicts[0]['sides'])==2
    assert (a,b,c,e,f)==tuple((x+'\n',[]) for x in '11011')
