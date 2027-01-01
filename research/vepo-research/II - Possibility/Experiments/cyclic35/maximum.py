from final import *
from real import components

class Width(Focus):
    def trim(self,laws):
        dims={}
        for p in laws:
            key=tuple(m for m,g in p.groups)
            dims[key]=max(dims.get(key,0),len(p.losses))
        out=[p for p in laws if len(p.losses)==dims[tuple(m for m,g in p.groups)]]
        self.dropped+=len(laws)-len(out)
        return out

if __name__=='__main__':
    tag,f,g,off=next(instances())
    profile,_=optimize(g,f,off)
    s,h,l=profile[-1]
    hi,lo=-h,-l
    gains=[value(x,g) for x in components(f,hi^lo)]
    weights=sorted(map(abs,gains))
    t=30237
    lower=band(weights,(s+sum(weights))//2-t,Counter())
    print('witness',log2(lower),len(weights),len(profile))
    assert lower.bit_length()==len(weights)==len(profile)-1
    b=Width()
    try:
        core,isolates=focus(f,g,off,b)
        print('core',len(core),len(isolates),b,b.dropped)
        count,win=pick(core,isolates,t,lower,b)
        print('ratio',count/lower,'work',b.scans)
        if win is None: win=lo,hi
        Path(sys.argv[2]).write_text(json.dumps([[tag,75,t,count,win]])+'\n')
    except OverflowError as e: print('abstain',tag,e,b)
