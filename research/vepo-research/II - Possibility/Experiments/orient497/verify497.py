from lean475 import *
import ctypes as c
from hashlib import sha256
import subprocess,tempfile

def replay(target,pivot,expected,B,program,ts,names,D,fixed,menus,W):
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
        f.touches.argtypes=f.toggle.argtypes
        f.score_at.argtypes=f.toggle.argtypes
        f.score_at.restype=c.c_uint32
        f.weighted.restype=c.c_uint32
        f.lookup.argtypes=[c.c_void_p,c.c_char_p,c.c_size_t]
        f.measured.argtypes=[*f.lookup.argtypes,c.POINTER(c.c_uint)]
        steps=c.c_uint()
        state=c.create_string_buffer(f.size_state())
        f.init(state)
        mask=0
        previous={}
        def verify(force=False):
            cursor=0
            excess=0;observed=defaultdict(set)
            for s in assemble(D,fixed,mask):observed[len(s)].add(s.encode())
            W.charge('unions',sum(map(len,observed.values())))
            for n,t in ts.items():
                d=t.encode(observed[n])
                if previous.get(n,(None,))[0]!=d or force:
                    if d:
                        W.charge("reference",sum(map(len,t.columns)))
                        scores=t.direct(d)
                        cost,pos=min((v,i) for i,v in enumerate(scores) if i in menus[n])
                        gap=cost-min(scores)
                        cost+=t.mass
                    else:cost,pos,gap=0,-1,0
                    previous[n]=(d,cost,pos,gap)
                    for s in t.words+[bytes([u])*n for u in [0,128,255]]:
                        ok,v=t.lookup(d,pos,s)
                        assert ok==(s in observed[n])
                        assert f.measured(state,s,n,c.byref(steps))==2*v+ok
                        W.charge("cases",1)
                        W.charge("candidate",steps.value)
                        W["worst"]=max(W["worst"],steps.value)
                        W.charge("probes",v)
                _,cost,pos,gap=previous[n]
                assert f.selected(state,n)==pos and f.weighted(state,n)==cost
                if force:
                    allcost=t.direct(d)
                    for i in menus[n]:
                        assert f.score_at(state,cursor)==t.mass+allcost[i]
                        W.charge('all_scores',1)
                        cursor+=1
                W.charge("lengths",1)
                excess+=gap
            assert 0<=excess<=B
            W["peak"]=max(W["peak"],excess)
        verify(True)
        assert f.toggle(state,len(names))==-1
        rng=Random(475)
        for i in list(range(len(names)))+list(reversed(range(len(names))))+[rng.randrange(len(names)) for _ in range(128)]:
            assert f.toggle(state,i)==0
            mask^=1<<i
            verify(mask==0 or mask==(1<<len(names))-1)
        verify(True)
        for k in bits(mask^target):
            assert f.toggle(state,k.bit_length()-1)==0
            mask^=k
        assert mask==target
        verify(True)
        assert f.touches(state,pivot)==expected
        mask^=1<<pivot
        verify(True)
        assert f.touches(state,pivot)==expected
        mask^=1<<pivot
        verify(True)
        assert W['peak']==B
        return len(state)
