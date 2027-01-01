from builder475 import *
import ctypes as c
from hashlib import sha256
import subprocess,tempfile

def replay(program,ts,names,D,fixed,menus,W):
    with tempfile.TemporaryDirectory() as directory:
        tmp=Path(directory)
        src=tmp/'index.c'
        src.write_text(program)
        lib=tmp/'index.so'
        options=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
        subprocess.run(['cc','-std=c11','-O0','-Wall','-Wextra','-Werror',*options,src,'-o',lib],check=True)
        f=c.CDLL(str(lib))
        f.size_state.restype=c.c_size_t
        f.init.argtypes=[c.c_void_p]
        f.init.restype=None
        for func in [f.toggle,f.selected,f.weighted]:func.argtypes=[c.c_void_p,c.c_uint]
        f.weighted.restype=c.c_uint32
        f.lookup.argtypes=[c.c_void_p,c.c_char_p,c.c_size_t]
        state=c.create_string_buffer(f.size_state())
        f.init(state)
        mask=0
        previous={}
        def verify(force=False):
            observed=defaultdict(set)
            for s in assemble(D,fixed,mask):observed[len(s)].add(s.encode())
            W.charge('unions',sum(map(len,observed.values())))
            for n,t in ts.items():
                d=t.encode(observed[n])
                if previous.get(n,(None,))[0]!=d or force:
                    if d:
                        W.charge("reference",sum(map(len,t.columns)))
                        scores=t.direct(d)
                        cost,pos=min((v,i) for i,v in enumerate(scores) if i in menus[n])
                        assert cost==min(scores)
                        cost+=t.mass
                    else:cost,pos=0,-1
                    previous[n]=(d,cost,pos)
                    for s in t.words+[bytes([u])*n for u in [0,128,255]]:
                        ok,v=t.lookup(d,pos,s)
                        assert ok==(s in observed[n])
                        assert f.lookup(state,s,n)==2*v+ok
                        W.charge("cases",1)
                        W.charge("probes",v)
                _,cost,pos=previous[n]
                assert f.selected(state,n)==pos and f.weighted(state,n)==cost
                W.charge("lengths",1)
        verify(True)
        assert f.toggle(state,len(names))==-1
        rng=Random(475)
        for i in list(range(len(names)))+list(reversed(range(len(names))))+[rng.randrange(len(names)) for _ in range(128)]:
            assert f.toggle(state,i)==0
            mask^=1<<i
            verify(mask==0 or mask==(1<<len(names))-1)
        verify(True)
        return len(state)
def main():
    L,W,A=Work(),Work(),Work()
    names,D,fixed,C,ts=lazydata(sys.argv[1],L)
    models={n:make(t,C,W) for n,t in ts.items()}
    print("lazy",dict(L),dict(W),flush=True)
    for compact in [True,False]:
        A,U,V=Work(),Work(),Work()
        menus={n:(select if compact else minimum_entries)(M,A) for n,M in models.items()}
        program,size,arrays=compile_file(ts,models,menus,len(names),U,compact)
        print("mode",compact,size,sha256(program.encode()).hexdigest(),len(arrays['dest']),dict(U),flush=True)
        try:print("state",compact,replay(program,ts,names,D,fixed,menus,V),flush=True)
        finally:print(dict(A),dict(L),dict(V),flush=True)
if __name__=="__main__":main()
