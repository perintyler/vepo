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
    calls=[]
    def v(*a,**k):
        calls.append(a)
        return run(binary,*a,**k)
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
    results={}
    for d in ('A','B','E','D'):
        v('new',d,'--author',d)
        if d!='E': edit(d,p,'1\n')
        results[d]=observe(d,p)
    for d in ('C','F'):
        v('fork','A',d)
        if d=='C': edit(d,p,'0\n')
        else: edit(d,'s.ts',obj(1,0))
        results[d]=observe(d,p)
    assert read("A",p)["delta_id"]!=read("F",p)["delta_id"]
    for word in ('AC','BC','ACA','BCB','ACE','BCE','ACD','BCD','FC','FCE'):
        results[word]=join('join'+word,p,*word)
    print(results,flush=True)
    expect=dict(A=1,B=1,C=0,E=0,D=1,F=1,AC=0,BC=1,ACA=0,BCB=1,
                ACE=0,BCE=1,ACD=1,BCD=1,FC=0,FCE=1)
    assert results=={k:(f'{x}\n',[]) for k,x in expect.items()}
    print('vepo calls',len(calls))
