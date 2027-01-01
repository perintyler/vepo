from gradient769 import *
from spectrum763 import Spectrum,Reform,biased
from pathlib import Path
import ast

def forward(z,sign,w):
    # Reuse every unchanged vector. New vectors use original local degrees.
    c=z.circuit
    values={}
    def v(e):return values.get(e.proof,c.values[e.gate])
    for p in c.live:
        w.charge('scan',1)
        op,a,b,base=c.proofs[p]
        if op=='lit':
            if b==-sign:values[p]=[]
            elif a.proof in values:values[p]=v(a)
            continue
        if a.proof not in values and b.proof not in values:continue
        x,y=v(a),v(b)
        w.charge('affected',1)
        if op=='mul':
            if not x or not y:
                values[p]=[]
                continue
            w.charge("pairs",len(x)*len(y))
            length=len(x)+len(y)-1
            w.charge("slots",length,2000000)
            u=[0]*length
            for j,t in enumerate(x):
                if t:
                    for i,r in enumerate(y):u[j+i]+=r*t
        else:
            lo=a.shift-base
            hi=b.shift-base
            length=max(len(x)+lo,len(y)+hi)
            w.charge("slots",length,2000000)
            u=[0]*length
            for j,t in enumerate(x):u[lo+j]=t
            for i,r in enumerate(y):u[hi+i]+=r
        assert max(u,default=0).bit_length()<=8192
        values[p]=u
    return {c.root.shift+j:t for j,t in enumerate(v(c.root)) if t}

def trial(key,args):
    gc.collect()
    memory()
    delay=8 if key==((16,0),5) else 2
    z=EffectSpectrum(*args,delay=delay)
    lines=Path(__file__).with_name("scope.log").read_text().splitlines()
    observed={}
    for line in lines:
        prefix='counts '+str(key)+' '
        if line.startswith(prefix):
            d,counts=line[len(prefix):].split(' ',1)
            observed[int(d)]=ast.literal_eval(counts)
    a=Reform(args)
    seq=biased(a,delay)[0]
    for j in [min(z.signs),sorted(z.signs)[len(z.signs)//2]]:
        w=Budget()
        t=forward(z,z.signs[j],w)
        print('pinned',key,j,dict(w))
        for d,c in observed.items():assert t.get(d,0)==c[j]
        gc.collect()
        zz=Spectrum(seq)
        try:
            other=zz.solve(a,seq,{j},set()) or {}
            assert other==t
            print('confirmed',key,j,len(t),zz.w['nodes'],zz.w['pairs'],sorted(observed))
        except OverflowError as e:print('unknown',key,j,str(e))
        del zz
if __name__=="__main__":
    for key,args in cases():
        if key in ['double',((16,0),5)]:trial(key,args)
