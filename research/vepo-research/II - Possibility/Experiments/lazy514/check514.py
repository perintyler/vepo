from make514 import *
import ctypes as c
from tempfile import TemporaryDirectory
import subprocess,sys
from spelling_files import assemble

def load(src,folder,tag):
    path=Path(folder)/(tag+'.c')
    path.write_text(src)
    lib=path.with_suffix('.so')
    opts=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
    subprocess.run(['cc','-std=c11','-O0','-Wall','-Wextra','-Werror',*opts,path,'-o',lib],check=True)
    f=c.CDLL(str(lib))
    f.size_state.restype=c.c_size_t
    f.init.argtypes=[c.c_void_p]
    f.init.restype=None
    f.toggle.argtypes=f.selected.argtypes=[c.c_void_p,c.c_uint]
    f.measured.argtypes=[c.c_void_p,c.c_char_p,c.c_size_t,c.POINTER(c.c_uint)]
    return f

def verify(src,prior,T,pairs,stable,extra):
    with TemporaryDirectory() as folder:
        old=load(prior,folder,'prior')
        old.touches.argtypes=old.toggle.argtypes
        new=load('#define TRACK\n'+src,folder,'lazy')
        prod=load(src,folder,'standalone')
        assert new.size_state()==prod.size_state()
        print('bytes',old.size_state(),prod.size_state())
        counters=(c.c_uint64*5).in_dll(new,'counts')
        old_state=c.create_string_buffer(old.size_state())
        new_state=c.create_string_buffer(new.size_state())
        N=len(pairs)
        for mode in ('rare','sparse','all','membership'):
            old.init(old_state)
            new.init(new_state)
            assert new.toggle(new_state,N)==-1
            for j in range(len(counters)):counters[j]=0
            rng=Random(513)
            flips=[*range(N),*reversed(range(N)),*[rng.randrange(N) for _ in range(extra)]]
            seen={}
            x=0
            w=Work()
            for step,i in enumerate(flips):
                count=old.touches(old_state,i)
                assert count>=0 and new.toggle(new_state,i)==0
                w.charge('signed',count)
                x^=1<<i
                if mode=='rare' and step%64:continue
                if mode=='membership':
                    if step>=2*N and step%8:continue
                    keys=assemble(pairs,stable,x)
                    active={n:set() for n in T}
                    for s in keys:active[len(s)].add(s)
                for n in T if mode in ('all','membership') else [rng.choice(list(T))]:
                    a=old.selected(old_state,n)
                    b=new.selected(new_state,n)
                    assert a==b
                    w.charge('select',1)
                    if mode=='membership' and seen.get(n)!=active[n]:
                        seen[n]=active[n]
                        for s in T[n].words+[bytes([k])*n for k in (0,128,255)]:
                            p,q=c.c_uint(),c.c_uint()
                            ok=old.measured(old_state,s,n,c.byref(p))
                            result=new.measured(new_state,s,n,c.byref(q))
                            assert ok==result and p.value==q.value and (result&1)==(s in keys)
                            w.charge('cases',1)
                            w.charge('probes',result//2)
                            w.charge('candidate',p.value)
            print(mode,list(counters),dict(w))
if __name__=='__main__':verify(*make(),512)
