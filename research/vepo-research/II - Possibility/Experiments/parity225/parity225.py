from overlay_menu import Overlay,bill
from pathlib import Path
import subprocess,tempfile
from hashlib import sha256
from products import bits
prefix="crates/vepo-cli/src/"

def generate(k,extra):
    K=(1<<k)-1
    U=(1<<(k+extra))-1
    coeff={s:-(-2)**s.bit_count()for s in range(1,K+1)}
    coeff[U]=coeff.get(U,0)+(-1)**k
    main=''.join(f'mod m{s};\n'for s in coeff)
    main+='fn main(){\n'+''.join(f'    crate::m{U}::q{i}();\n'for i in range(k+extra))+'}\n'
    old,new,target=({prefix+'main.rs':main.encode()}for _ in range(3))
    for s,c in coeff.items():
        j=1 if s==U else U if s==K else s+1
        path=prefix+f'm{s}.rs'
        link=f'pub fn link{s}(go: bool) {{ if go {{crate::m{j}::link{j}(false);}} }}\n'
        def bodies(bad):
            return ''.join('pub fn q%d() {%s}\n'%(i,' ' if bad else '') for i in range(k+extra)if s>>i&1)
        old[path]=bodies(c>0).encode()
        new[path]=(bodies(c<0)+link).encode()
        q=bodies(False).encode()
        assert len(q)<256*abs(c)
        target[path]=q.ljust(256*abs(c),b' ')
    return coeff,[old,new,target]

def check(files,ok):
    with tempfile.TemporaryDirectory() as tmp:
        for p,v in files.items():(Path(tmp)/Path(p).name).write_bytes(v)
        r=subprocess.run(['rustc','--edition=2021','--emit=metadata','-Awarnings','main.rs'],cwd=tmp,capture_output=True)
        if ok:assert r.returncode==0,r.stderr
        else:assert r.returncode and b'E0425' in r.stderr
        print('rustc',r.returncode,r.stderr.count(b'E0425'))

def run():
    print(subprocess.check_output(['rustc','--version']).decode().strip())
    for k in range(2,7):
        for extra in (0,1):
            coeff,files=generate(k,extra)
            z=Overlay(*files)
            K=(1<<k)-1
            U=(1<<(k+extra))-1
            assert list(z.roots)==['q'+str(i) for i in range(k+extra)]
            assert len(z.groups.ids)==1 and len(z.bases)==2
            actual={}
            for p,(a,b,c,g) in zip(z.paths,z.terms):
                if not g:continue
                assert (not a)!=(not b)
                actual[a|b]=c if a else -c
            assert actual=={p:c*256 for p,c in coeff.items()}
            for m in range(U+1):
                a,b=[bill(z.terms,m,x)for x in range(2)]
                f=0 if not m else (-1)**(k-(m&K).bit_count())
                assert a-b==256*f
                out=z.answer(z.names(m))
                assert out['overlay_bytes']==min(a,b)
                if m:assert int(out['base'],16)==int(f>0)
                sparse=(-1)**k-sum((-2)**s.bit_count()for s in range(1,K+extra)if s&m)
                if not extra:sparse-=(-2)**k
                assert not m or sparse==f
            print(k,extra,len(coeff),len(z.groups.clauses),U+1,[sum(map(len,d.values()))for d in files],z.parser,z.work,flush=True)
            if k==6 and not extra:
                a,b,c=files
                path=prefix+'m1.rs'
                for d in files:check(d,True)
                check(a|{path:b[path]},False)
                check(b|{path:a[path]},False)
if __name__=='__main__':run()
