from control912 import *

def panel(src,ref,lex,syn):
    w=Budget()
    w.charge('live',128)
    a=Existential(*src,w)
    chunks=[(*q,0) for q in terms(a)]
    assert [[p,[r,g],n] for p,t,r,g,n,z in chunks]==ref['K']
    streams=dict(zip(a.atlas.paths,a.atlas.streams,strict=True))
    blobs=[streams[p][i][1] for p,i,*_ in chunks]
    w.charge('chunks',len(blobs),20000)
    codes=shapes(syn,blobs,w)
    assert set(codes)<={2,3}
    paths=defaultdict(list)
    for j,(path,i,*_) in enumerate(chunks):paths[path].append(j)
    groups=[]
    summary=Counter()
    for p,ids in paths.items():
        if any(g for g,b in streams[p]):
            assert all(blobs[j].endswith(b'\n') for j in ids)
            summary['variable']+=1
        else:
            assert len(ids)==1
        summary['max_bytes']=max(summary['max_bytes'],sum(len(blobs[j]) for j in ids))
        assert summary['max_bytes']<2**21
        head=[[i] for i in ids if codes[i]==3] or [[]]
        for k,i in enumerate(reversed([i for i in ids if codes[i]==2])):
            head[k%len(head)].append(i)
        groups.extend(head)
    assert sorted(j for g in groups for j in g)==list(range(len(chunks)))
    summary.update(chunks=len(chunks),groups=len(groups),seams=len(chunks)-len(groups),
                   combined=sum(len(g)>1 for g in groups),max_chunks=max(map(len,groups)),
                   attrs=codes.count(3),paths=len(paths))
    w.charge('live',128)
    w.charge('lexbytes',sum(map(len,blobs)))
    work=Budget()
    original=parse(syn,blobs,work)
    joined=Budget()
    for j in range(0,len(groups),6):
        g=groups[j:j+6]
        slices=[[blobs[i] for i in ids] for ids in g]
        results=check(lex,slices)
        for k,(ok,n) in enumerate(results):
            assert ok,(ref['key'],j+k,g[k])
            w.charge('tokens',n,20000000)
        parsed=parse(syn,[b''.join(s) for s in slices],joined)
        check_positions(g,chunks,original,parsed)
        w.charge('live',128)
    summary['records']=work['records']-len(chunks)
    assert work['source_bytes']==joined['source_bytes']
    assert work['records']-len(chunks)==joined['records']-len(groups),(work,joined)
    return dict(key=ref['key'],summary=summary,work=w,parse=joined)

def main(folders):
    refs={r['key']:r for r in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines())}
    with lexical() as lex, reader() as syn:
        controls(lex)
        assert shapes(syn,[b'#!/bin/false\nfn f(){}\n',b'fn f(){}\n#![x]\n'],Budget())==[-2,-1]
        for key,end,ids,src in sources(folders):
            gc.collect()
            assert ids==refs[key]['refs']
            print(json.dumps(panel(src,refs[key],lex,syn),sort_keys=True),flush=True)
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
