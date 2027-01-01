from policy import *
def test():
    a={b'x':[('A',None)]}
    d={(b'x','C',None)}
    p={'A':1,'C':2}
    assert not graph([(a,d),({},d)],p)[2] and (1,2) in graph([(a,d),({},set())],p)[2]
def sizes(index,edges):
    g=Groups(list(index),[(-j.bit_length(),k.bit_length()) for j,k in edges])
    return sorted([x.bit_count() for x in g.units],reverse=True)[:3]
def run():
    records=load('sensitivity149','records')
    info=load('integrity144','integrity')
    for tag,r,a,b in cases143(sys.argv[1:]):
        index={p:1<<i for i,p in enumerate(info[tag]['paths'])}
        def project(inputs,mask):
            flags={p:records[sha256(buf).hexdigest()][0] for p,buf in inputs.items() if buf}
            P,D=endpoint(inputs,records,'arity')
            uses=set()
            for n,p,(argc,kind) in D:
                if len(P.get(n,()))==1:
                    q,(size,recv)=P[n][0]
                    if mask&1 and not (size==argc+(kind==2) and (kind!=2 or recv)):continue
                    if mask&4 and p.split('/')[1]!=q.split('/')[1]:continue
                    if mask&8 and (flags[p] or flags[q]):continue
                if mask&2 and kind==2:continue
                uses.add((n,p,None))
            return {k:[(path,None) for path,_ in v] for k,v in P.items()},uses
        plain=[project(x,0) for x in [a,b]]
        edges=graph(plain,index)[2]
        base=reach(len(index),edges)
        for mode in [0,1,2,4,7,8,15]:
            filtered=[project(x,mode) for x in [a,b]]
            gone=(plain[0][1]-filtered[0][1]) | (plain[1][1]-filtered[1][1])
            fixed=[(p,d-gone) for p,d in plain]
            direct=graph(filtered,index)[2]
            kept=graph(fixed,index)[2]
            assert set(kept)<=set(edges)
            newonly={e for e,v in kept.items() if v['new']}
            extra=len(reach(len(index),direct)-base)
            print(tag,mode,len(kept),sizes(index,kept),sizes(index,newonly),sizes(index,direct),extra,flush=True)
if __name__=='__main__':
    test()
    run()
