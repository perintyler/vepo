from metadata import *
from itertools import combinations,product

def assemble(root):
    x,y=collect(root)
    ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
    a,b=[fetch(ix,root,r) for r in REFS]
    def const(d):
        return re.search(rb'const SLOT_MARKER_FILES: [^=]*= &\[[^\]]+\];',d["crates/vepo-core/src/types.rs"])[0]
    keys=sorted(y)
    assert const(a)==const(b) and x[keys[972]]==y[keys[972]]
    marks=re.findall('"([^"]+)"',const(a).decode())
    anywhere=re.findall('^ +"([^"]+)",$',item(y,1838).decode(),re.M)
    assert len(marks)==10 and len(anywhere)==9
    names=marks+anywhere+["tmp","log"]
    assert len(set(names))==21 and all(re.fullmatch('[A-Za-z0-9_.-]+',s) for s in names)
    pre=b'mod vepo_core {\n'+const(a)+b'\n'+item(y,972)+b'}\nmod vepo_project { pub mod local_files {\n'+item(y,1604)+b'}}\n'
    bodies=[b"".join(x[keys[i]]) for i in [73,153]]+[item(y,65)+item(y,73),item(y,153),item(y,1838)]
    for i,body in enumerate(bodies):
        pre+=module(i,b'use crate::{vepo_core,vepo_project};\n'+body+b'\npub fn test(p:&str)->bool{should_skip_watch_path(p)}\n')
    return names,pre

def basis(names):
    return [""]+[p for n in names for p in (n,n+"/","/"+n,"/"+n+"/")]

def atoms(names,s):
    bits=int(s=="")
    parts=s.split("/")
    for i,w in enumerate(parts):
        if w in names:
            pos=0 if len(parts)==1 else 1 if i==0 else 2 if i==len(parts)-1 else 3
            bits|=1<<(1+names.index(w)*4+pos)
    return bits

def run(exe,src,paths):
    assert len(src)<131072 and len(paths)<=50000 and not any("\n" in s or "\r" in s for s in paths)
    print("program",len(src),sha256(src).hexdigest())
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as tmp:
        p=Path(tmp)/"test"
        subprocess.run([exe,"--edition=2021","-Awarnings","-Ccodegen-units=1","-o",p,"-"],input=src,check=True,cwd=tmp)
        data=("\n".join(paths)+"\n").encode()
        out=subprocess.check_output([p],input=data,cwd=tmp)
        print("cases",len(paths),len(data),len(out),sha256(out).hexdigest())
        assert len(out)==len(paths)
        return out

MAIN=b"""fn main(){
    for row in std::io::stdin().lines(){
        let p=row.unwrap();
        let b=[m0::test(&p),m1::test(&p),m2::test(&p),m3::test(&p),m4::test(&p)];
        let mut mask=0u8;
        for (i,v) in b.into_iter().enumerate() {mask|=(v as u8)<<i;}
        std::io::Write::write_all(&mut std::io::stdout(),&[mask]).unwrap();
    }
}
"""
if __name__=="__main__":
    exe=compiler()
    names,pre=assemble(sys.argv[1])
    check(exe,pre,True)
    tests=basis(names)
    alphabet=names+["","中","target!","δ\n".strip()]
    paths=tests+["/".join(t) for k in range(1,4) for t in product(alphabet,repeat=k)]
    out=run(exe,pre+MAIN,paths)
    assert [atoms(names,t) for t in tests]==[1<<i for i in range(len(tests))]
    masks=[sum(1<<j for j,a in enumerate(out[:len(tests)]) if a>>i&1) for i in range(5)]
    for i,m in enumerate(masks):
        print(i,hex(m),m.bit_count(),[names[j] for j in range(len(names)) if m>>(1+4*j)&15])
    for s,v in zip(paths,out,strict=True):
        a=atoms(names,s)
        assert v==sum(1<<i for i,m in enumerate(masks) if m&a)
    for i,j in combinations(range(5),2):
        a,b=masks[i],masks[j]
        print("directional",i,j,[(d.bit_count(),min((s for k,s in enumerate(tests) if d>>k&1),key=len,default=None)) for d in (a&~b,b&~a)])
    pair=atoms(names,"target/log")
    assert pair.bit_count()==2 and all(atoms(names,t)&pair!=pair for t in tests)
    print("policies",1<<len(tests),"joint signatures",len(set(atoms(names,p) for p in paths)))

