from leaf402 import *
from hashlib import sha256
def compiler():
    exe=Path(subprocess.check_output(["rustup","which","rustc"],text=True).strip())
    assert sha256(exe.read_bytes()).hexdigest()=="34a8f7034eeb844189a3c36ebb3fe36c2193fdb47b60028eb7f9392cb1f62484"
    print(subprocess.check_output([exe,"-vV"],text=True).strip())
    return exe

def check(exe,b,ok):
    assert len(b)<131072
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as tmp:
        r=subprocess.run([exe,"--edition=2021","-Awarnings","--error-format=json","--crate-type=lib","--emit=metadata","-"],cwd=tmp,input=b,capture_output=True)
        err=[json.loads(line) for line in r.stderr.splitlines()]
        codes=Counter(e["code"]["code"] for e in err if e.get("code"))
        print("metadata",len(b),sha256(b).hexdigest(),r.returncode,sorted(codes.items()))
        assert r.returncode==(0 if ok else 1)
        return codes
def item(y,i):
    return b"".join(y[sorted(y)[i]])+b"\n"
def module(i,body):
    return b"mod m%d {\n"%i+body+b"}\n"

if __name__=="__main__":
    exe=compiler()
    x,y=collect(sys.argv[1])
    keys=sorted(y)
    both=[i for i,k in enumerate(keys) if k in x and x[k]!=y[k] and x[k][0]==y[k][0] and re.search(rb'fn \w+\(\w+: &str\)\s*-> bool\s*$',y[k][0])]
    print("paired",both)
    assert both==[73,153]
    pairs=b"".join(module(2*i+j,b"".join(z[keys[i]])) for i in both for j,z in enumerate((x,y)))
    assert check(exe,pairs,False)=={"E0433":4,"E0425":1}
    selected=[53,213,508,614,879,907,1012,1129,1166,1168,1176,1181,1188,1191,1194,1203,1212,1213,1243,1244,1245,1251,1270,1272,1298,1345,1604,1614,1652,1789,1803]
    deps={1176:1181,1191:1194,1245:1244,1614:1652}
    print("reviewed",len(selected),"with dependencies",deps)
    check(exe,b"".join(module(i,item(y,i)) for i in selected if i not in deps),True)
    check(exe,b"".join(module(i,item(y,i)+item(y,j)) for i,j in deps.items()),True)
    for arg,ty in [(b'0',b'u32'),(b'()',b'()'),(b'()',b'u32')]:
        c=check(exe,b"fn f(){g("+arg+b")}fn g(_:"+ty+b"){}",arg!=b"()" or ty==b"()")
    assert c=={"E0308":1}
