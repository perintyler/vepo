from pack452 import *
import ctypes as c
import subprocess
from tempfile import TemporaryDirectory
def native(data,fixture=False):
    words,A=pack(data)
    with TemporaryDirectory() as folder:
        src=Path(folder)/"family.c"
        lib=Path(folder)/"family.dylib"
        src.write_text(code(A))
        subprocess.run(["cc","-std=c11","-O0","-dynamiclib","-Wall","-Wextra","-Werror",src,"-o",lib],check=True)
        f=c.CDLL(str(lib))
        f.size_state.restype=c.c_size_t
        f.init.restype=None
        f.init.argtypes=[c.c_void_p]
        f.lookup.argtypes=[c.c_void_p,c.c_char_p,c.c_size_t]
        f.weighted.restype=c.c_uint
        for func in [f.weighted,f.selected,f.toggle]:func.argtypes=[c.c_void_p,c.c_uint]
        state=c.create_string_buffer(f.size_state())
        f.init(state)
        print("mutable",len(state))
        pos={s:i for i,s in enumerate(words)}
        cur={n:t.fixed for n,t in data.items()}
        L=Work()
        def check(n):
            t=data[n]
            d=cur[n]
            v,i=t.choose(d)
            L.charge("score",sum(map(len,t.roots)))
            assert v==f.weighted(state,n) and f.selected(state,n)==(-1 if i is None else i)
            for s in t.words+[b"\xff"*n,b"\x00"*n,b"\x80"*n]:
                hit,cnt=t.lookup(d,i,s)
                assert f.lookup(state,s,n)==cnt*2+hit
                L.charge("cases",1)
                L.charge("probes",cnt)
        def flip(s):
            assert f.toggle(state,pos[s])==0
            n=len(s)
            cur[n]^=data[n].index[s]
            L.charge("updates",A["roots"][n+1]-A["roots"][n])
            check(n)
        assert f.lookup(state,b"",0)==0 and f.toggle(state,len(words))==-1
        for n in data:check(n)
        for s in words:
            if data[len(s)].old&data[len(s)].index[s]:flip(s)
        assert all(cur[n]==t.old for n,t in data.items())
        for s in words:flip(s)
        assert all(cur[n]==t.new for n,t in data.items())
        for s in words[::-1]:flip(s)
        rng=Random(452)
        for _ in range(100 if fixture else 2048):flip(rng.choice(words))
        for n in data:check(n)
        print("verified",dict(L))
if __name__=="__main__":
    (a,_),(b,B)=acquire(sys.argv[1])
    L=Work()
    data={n:Dictionary(n,a[n],b[n],B[n],L) for n in sorted(a.keys()|b.keys())}
    native(data)
    print(dict(L))
