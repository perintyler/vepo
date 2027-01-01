from probe405 import *

def emit(t,i):
    def branch(tree):
        if tree is True:
            return "true"
        j,by=tree
        return "match s[%d]{"%j+",".join(f"{a}=>{branch(v)}" for a,v in by.items())+",_=>false}"
    return ("""fn f%d(path:&str)->bool{
    if path.is_empty(){return true}
    let mut it=path.as_bytes().split(|&b| b==47).peekable();
    let mut first=true;
    while let Some(s)=it.next(){
        let pos=match (first,it.peek().is_some()){
            (true,false)=>0,(true,true)=>1,(false,false)=>2,(false,true)=>3,
        };
        if match (pos,s.len()){
"""%i+"".join(f"({p},{n})=>{branch(v)},\n" for (p,n),v in t.items())+"""
            _=>false,
        } {return true}
        first=false;
    }
    false
}
""").encode()
if __name__=="__main__":
    names,pre=assemble(sys.argv[1])
    d=dictionary(names)
    pairs=list(profiles(sys.argv[1],names))
    trees=[train(d,samples(d,pairs[j][1])[0],0)[0] for j in [1,3]]
    src=pre+b"".join(emit(t,i) for i,t in enumerate(trees))
    prog=src+MAIN.replace(b'm0::test(&p),m1::test(&p),m2::test(&p),m3::test(&p)',b'f0(&p),f1(&p)')
    cases=set(basis(names))
    for label,p in pairs:
        cases.update(p)
    for x in names:
        for j in range(len(x)):
            for ch in "?!/λ":
                y=x[:j]+ch+x[j+1:]
                cases.update([y,"/"+y,y+"/","/"+y+"/"])
    cases.update("/".join(t) for t in product(names+["","中"],repeat=3))
    paths=sorted(cases)
    out=run(compiler(),prog,paths)
    assert all(z==(7 if atoms(names,p)&MASK else 0) for p,z in zip(paths,out,strict=True))
    print("accepted",out.count(7),"rejected",out.count(0))
