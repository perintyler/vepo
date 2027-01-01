from fixed911 import traced,read,pack,sha256,subprocess
from buffer881 import sources,reader,Budget,gc,sys,json,Path
from source_space import Existential,seam_guards,shapes
from occurrence_counts import terms
from collections import Counter

E=Path(sys.argv[1])
def tests(binary):
    basic=[b'fn f(){}\n',b'#![allow(unused)]\n',b'fn f(){}\nfn g(){}\n']
    pos,one=read(binary,basic,True)
    normal,two=read(binary,basic)
    assert pos==[(1,1,1),(0,0,0),(2,1,1)] and normal==[(1,0,0),(0,0,0),(2,0,0)] and one==two
    a,b=basic[:2]
    assert shapes(binary,[a,b,a+b,b+a],Budget())==[2,1,-1,3]
    def toy(seq):
        enabled=False
        for x in seq:
            if x=='x' and enabled:return False
            enabled=x=='a'
        return True
    assert all(toy(t) for t in ['a','b','x','abx']) and not toy('ax')
    print(json.dumps(dict(test=pos,normal=normal),sort_keys=True),flush=True)
def case(src,ref,binary,patched):
    w=Budget()
    w.charge('live',128)
    a=Existential(*src,w)
    chunks=[(*t,0) for t in terms(a)]
    assert [[p,[r,g],n] for p,t,r,g,n,z in chunks]==ref['K']
    streams=dict(zip(a.atlas.paths,a.atlas.streams,strict=True))
    parts=[streams[p][t][1] for p,t,*_ in chunks]
    assert all(len(b)==k[4] for b,k in zip(parts,chunks))
    variable={p for p,seq in streams.items() if any(g for g,b in seq)}
    w.charge('chunks',len(parts),20000)
    w.charge('live',128)
    codes=shapes(binary,parts,w)
    guards=seam_guards(chunks,parts,codes,w)
    assert set(guards)<=set(map(tuple,ref['F']))
    n=sum(map(len,parts))
    w.charge('bytes',n)
    counts=Counter()
    data=[]
    odd=[]
    for j in range(0,len(parts),16):
        work=parts[j:j+16]
        w.charge('live',128)
        if patched:
            traces,h=read(binary,work)
            for i,(items,end,left) in enumerate(traces,j):
                path=chunks[i][0]
                group='changing' if path in variable else 'frozen'
                counts[group]+=1
                counts['items']+=items
                counts[group+'_with_items']+=int(items!=0)
                assert bool(codes[i]&2)==bool(items)
                if end or left:
                    odd.append([i,items,end,left])
                    counts[group+'_touched']+=1
        else:
            buf=b''.join(pack('<I',len(b))+b for b in work)+bytes(4)
            out=subprocess.check_output([binary],input=buf)
            w.charge('records',len(out.splitlines())-len(work),400000)
            assert len(out)<=80000000 and out.splitlines().count(b'file 0')==len(work)
            h=sha256(out).hexdigest()
        data.append(h)
    w.charge('live',128)
    return dict(digest=sha256(''.join(data).encode()).hexdigest(),work=w,counts=counts,
                guards=len(guards),odd=odd,shapes=Counter(codes),variable=len(variable))

def main(folders):
    refs={r['key']:r for r in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines())}
    records={}
    for patched in [False,True]:
        with (traced() if patched else reader()) as binary:
            if patched:tests(binary)
            for key,end,ids,src in sources(folders):
                gc.collect()
                assert ids==refs[key]['refs']
                record=case(src,refs[key],binary,patched)
                if patched:
                    base=records[key]
                    for j in ['digest','guards','shapes','variable']:assert record[j]==base[j]
                else:records[key]=record
                print(json.dumps(dict(record,key=key,patched=patched),sort_keys=True),flush=True)
main([Path(f) for f in sys.argv[2:]])
