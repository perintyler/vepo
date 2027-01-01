"""Check leased dependencies by writing an existing package leaf in a disposable installation."""
import sys,subprocess as sp,json,os,tempfile
from pathlib import Path
from isolation import env

def probe(e,kind):
    with tempfile.TemporaryDirectory() as d:
        t=Path(d);h=t/'repo';h.mkdir()
        def run(*args):
            return sp.run(args,check=True,cwd=h,env=env(t),capture_output=True,text=True,timeout=60).stdout.strip()
        def slot(*args):return run(e,'slot',*args)
        run("git","init","-qb","main")
        (h/'.gitignore').write_text('node_modules/\n.vepo/\n')
        (h/'package.json').write_text('{"name":"demo","private":true,"dependencies":{"widget":"1.0.0"}}\n')
        p=Path('node_modules/widget')
        if kind=='pnpm':
            content="lockfileVersion: '9.0'\n"
            (h/'pnpm-lock.yaml').write_text(content)
            real=Path('.pnpm/widget@1.0.0/node_modules/widget')
            (h/'node_modules'/real).mkdir(parents=True)
            (h/'node_modules/.pnpm/lock.yaml').write_text(content)
            (h/p).symlink_to(real)
        else:
            (h/'package-lock.json').write_text('{"name":"demo","lockfileVersion":3}\n')
            (h/p).mkdir(parents=True)
        f=p/'index.js';(h/f).write_text('host')
        run("git","add",".");run("git","commit","-qm","base");run(e,'init')
        a=Path(slot('create','alpha'))
        result=dict(kind=kind,alias=(a/f).samefile(h/f),initial=(a/f).read_text())
        (a/f).write_text("alpha");result['host_after']=(h/f).read_text()
        slot('remove','alpha')
        b=Path(slot('create','beta'))
        result.update(reused=b==a,beta=(b/f).read_text())
        slot('remove','beta')
        print(json.dumps(result))
for kind in ('npm','pnpm'):probe(str(Path(sys.argv[1]).resolve()),kind)
