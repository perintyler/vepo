from paths403 import *
import watch_family as w
from watch_tree import walk
from random import Random

RUN=b"""
fn main(){
    use std::io::{Read,Write};
    let mut data=Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let mut out=Vec::new();
    let mut rows=data.as_slice();
    while !rows.is_empty(){
        let p=u128::from_le_bytes(rows[..16].try_into().unwrap());
        let n=u16::from_le_bytes(rows[16..18].try_into().unwrap()) as usize;
        let path=&rows[18..18+n];
        rows=&rows[18+n..];
        let (hit,count)=watch(path,p);
        out.push(hit as u8);
        out.extend_from_slice(&(count as u32).to_le_bytes());
        if let Ok(s)=std::str::from_utf8(path){
            for (mask,actual) in [(0x66662222622223,m0::test(s)),
                                  (0x66662222622223,m1::test(s)),
                                  (0x66662222622223,m2::test(s)),
                                  (0x666666666667,m3::test(s)),
                                  (0x67ffffffffe2222622223,m4::test(s))]{
                assert_eq!(watch(path,mask).0,actual);
            }
        }
    }
    std::io::stdout().write_all(&out).unwrap();
}
"""
def ref(plans,s,p):
    if not s:return int(p&1),0
    total=0
    parts=s.split(b'/')
    for j,u in enumerate(parts):
        pos=0 if len(parts)==1 else 1 if j==0 else 2 if j==len(parts)-1 else 3
        for local,on,h,t in plans.get((pos,len(u)),[]):
            if p&local==on:
                q,r=walk(t[p&h],u)
                total+=q
                if r:return 1,total
    return 0,total

def differential(root):
    names,pre=assemble(root)
    assert tuple(names)==w.NAMES
    assert sha256(pre).hexdigest()=="29cb3ea6248599ff4ed7a7a4cf3cdf78c15241f2774d417111b1c6c471b768e5"
    exe=compiler()
    ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
    w.read_snapshot=lambda ref:fetch(ix,root,ref)
    for v in (0,1):
        c=w.corpus(v)
        plans,stats=w.synthesize(w.NAMES,c)
        src=w.rust(plans).encode()
        assert src==Path(__file__).with_name("candidate"+("" if v else "--older")+".rs").read_bytes()
        b=pre+src+RUN
        assert len(b)<=160*1024
        cases={(w.SPLIT,s) for s in c}
        for (role,n),choices in plans.items():
            for _,on,h,trees in choices:
                for ctx in trees:
                    for name in names:
                        if len(name)==n:
                            a=name.encode()
                            for u in [a]+[a[:j]+b"!"+a[j+1:] for j in range(n)]:
                                cases.add((on|ctx,[u,u+b"/",b"/"+u,b"/"+u+b"/"][role]))
        rand=Random(409)
        for _ in range(8000):
            s="/".join(rand.choices(names+["","λ","none"],k=rand.randint(1,6))).encode()
            cases.add((rand.getrandbits(85),s))
        cases.update((1<<i,p.encode()) for i,p in enumerate(basis(names)))
        cases.update([(0,b""),(1,b""),((1<<85)-1,b"///\xff/log")])
        cases=sorted(cases)
        assert len(cases)<=50000
        raw=b"".join(p.to_bytes(16,"little")+len(s).to_bytes(2,"little")+s for p,s in cases)
        with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as tmp:
            runner=Path(tmp)/"tester"
            subprocess.run([exe,"--edition=2021","-Awarnings","-Ccodegen-units=1","-o",runner,"-"],input=b,cwd=tmp,check=True)
            out=subprocess.check_output([runner],input=raw,cwd=tmp)
        assert len(out)==5*len(cases)
        z=0
        for j,(p,s) in enumerate(cases):
            hit=out[5*j]
            count=int.from_bytes(out[5*j+1:5*j+5],"little")
            assert (hit,count)==ref(plans,s,p)
            assert hit==bool(p&atoms(names,s.decode(errors="replace")))
            if p==w.SPLIT:
                z+=c[s]*count
        assert z==stats["split"]
        print(v,len(cases),len(raw),len(b),sha256(out).hexdigest(),z)

if __name__=="__main__":
    differential(sys.argv[1])
