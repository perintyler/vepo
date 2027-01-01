from native446 import *

def pool(seqs):
    pool=bytearray()
    offsets={}
    last=b''
    for seq in sorted(set(seqs),key=lambda s:s[::-1],reverse=True):
        if not last.endswith(seq):
            pool.extend(seq)
        offsets[seq]=len(pool)-len(seq)
        last=seq
    return pool,offsets

def pack(g,ports,words):
    tail={1}
    for idx in range(2,len(g.nodes)):
        i,edges=g.nodes[idx]
        if len(edges)==1 and edges[0][1] in tail:tail.add(idx)
    active=set()
    end=set()
    def visit(u):
        if u<2 or u in active:return
        if u in tail:
            end.add(u)
            return
        active.add(u)
        for b,v in g.nodes[u][1]:visit(v)
    for roots in ports.values():
        for u in roots:visit(u)
    def seq(u):
        pos=bytearray()
        lit=bytearray()
        while u!=1:
            i,((b,u),)=g.nodes[u]
            pos.append(i)
            lit.append(b)
        assert len(pos)==len(set(pos))
        return bytes(pos),bytes(lit)
    end=sorted(end)
    active=sorted(active)
    runs=[seq(v) for v in end]
    positions,ix=pool(q for q,b in runs)
    literal,iy=pool(b for q,b in runs)
    # Assign a representative word by intersecting constraints per tested byte.
    words=sorted(words)
    matches=defaultdict(int)
    for i,w in enumerate(words):
        for j,c in enumerate(w):matches[j,c]|=1<<i
    witness=[]
    for pos,values in runs:
        mask=-1
        for i,c in zip(pos,values,strict=True):
            mask&=matches[i,c]
        assert mask
        witness.append(words[(mask&-mask).bit_length()-1])
    body,iw=pool(witness)
    print("active",len(active),"tails",len(end),"order",len(ix),len(positions),"literal",len(iy),len(literal),"words",len(iw),len(body))
    direct=len(literal)<len(body)
    tape=literal if direct else body
    ids={u:j for j,u in enumerate([0,1]+active+end)}
    P=[]
    B=[]
    E=[]
    R=[]
    I=[]
    for i,edges in [(0,[]),(0,[])]+[g.nodes[u] for u in active]:
        P.append((len(E)<<8)|i)
        for b,v in edges:
            B.append(b)
            E.append(ids[v])
    P.append(len(E)<<8)
    T=[(ix[pos]<<16)|(iy[vals] if direct else iw[word]) for (pos,vals),word in zip(runs,witness,strict=True)]
    for n in range(1+max(n for k,n in ports)):
        I.append(len(R)//3)
        for (k,m),(u,v) in sorted(ports.items()):
            if m==n:R.extend([k,ids[u],ids[v]])
    I.append(len(R)//3)
    limit=len(P)-1
    assert max(len(ids),len(positions),len(tape),*I)<65536 and len(E)<2**24
    for u,q in ids.items():
        if q<2:continue
        if q<limit:
            i,edges=g.nodes[u]
            start=P[q]>>8
            stop=P[q+1]>>8
            assert P[q]&255==i
            assert [(b,ids[v]) for b,v in edges]==list(zip(B[start:stop],E[start:stop]))
        else:
            pos,vals=seq(u)
            a=T[q-limit]>>16
            b=T[q-limit]&65535
            assert positions[a:a+len(pos)]==pos
            assert all(tape[b+(j if direct else i)]==vals[j] for j,i in enumerate(pos))
    return dict(p=(32,P),b=(8,B),e=(16,E),r=(16,R),i=(16,I),t=(32,T),a=(8,positions),w=(8,tape)),direct
def emit_packed(g,ports,words):
    arrays,direct=pack(g,ports,words)
    print("sizes",{n:len(row)*width//8 for n,(width,row) in arrays.items()})
    print("bytes",sum(len(row)*width//8 for width,row in arrays.values()),"direct",direct)
    code="#include <stdint.h>\n#include <stddef.h>\n"
    for name,(width,row) in arrays.items():
        assert 0<=min(row)<=max(row)<1<<width
        code+="static const uint"+str(width)+"_t "+name+"[]={"+",\n".join(",".join(map(str,row[j:j+24])) for j in range(0,len(row),24))+"};\n"
    code+="""
int classify(uint32_t k,uint32_t bit,const unsigned char *s,size_t n){
    if(k>642 || bit>1 || (!s && n))return -1;
    if(n>sizeof(i)/sizeof(i[0])-2)return 0;
    uint32_t lo=i[n],hi=i[n+1];
    if(lo==hi)return 0;
    while(lo+1<hi){
        uint32_t m=(lo+hi)/2;
        if(r[3*m]<=k)lo=m;
        else hi=m;
    }
    uint32_t q=r[3*lo+1+bit], count=0;
    const uint32_t limit=sizeof(p)/sizeof(p[0])-1;
    while(q>1 && q<limit){
        uint32_t row=p[q],stop=p[q+1]>>8;
        unsigned char c=s[row&255];
        count++;
        q=0;
        for(uint32_t j=row>>8;j<stop;++j)
            if(b[j]==c){q=e[j];break;}
    }
    if(q>=limit){
        uint32_t run=t[q-limit],off=run&65535;
        for(uint32_t j=0;count<n;++j){
            uint32_t pos=a[(run>>16)+j];
            count++;
            if(s[pos]!=w[off+OFFSET])return (int)(2*count);
        }
        q=1;
    }
    return (int)(count*2+q);
}
""".replace("OFFSET","j" if direct else "pos")
    print("source",len(code),sha256(code.encode()).hexdigest())
    return code
def main():
    import native446
    ts,order,L=load()
    x=get("joint438")
    assert sorted(x)==sorted(order)
    for t in ts.values():prepare(t)
    spec=list(designs(ts,x,L))
    keys={s for t in ts.values() for s,v in t.bits.items() if v&(t.fixed|t.opt)}
    native446.emit=lambda g,ports:emit_packed(g,ports,keys)
    for trie in (True,False):
        g,ports,scores=compile_dag(ts,spec,trie)
        native446.native(ts,x,spec,g,ports)
if __name__=="__main__":main()
