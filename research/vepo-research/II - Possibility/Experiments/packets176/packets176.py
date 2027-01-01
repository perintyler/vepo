from answer175 import *
from itertools import chain
def packets(t,files):
    w=Work()
    queries,local,target,stats=views(files,w)
    n=len(queries)
    send,receive=codec(local,files[:2])
    T=by_name(target)
    users=Counter()
    for i,q in enumerate(queries):
        for z in reach(T,[q],w):users[z]|=1<<i
    lex=common(files[:2])
    extras=[]
    for i,q in enumerate(queries):
        b=request(lex,q.decode())
        assert unrequest(lex,b).encode()==q
        if len(b)>2:extras.append((len(b)-2,1<<i))
    both=[]
    for start,r in enumerate(local):
        groups=defaultdict(list)
        for k in sorted(target.keys()|r.keys()):
            if r.get(k)!=target.get(k) and users[k[0]]:groups[users[k[0]]].append(k)
        packed={a:frame(send(w,start,changes,target)) for a,changes in groups.items()}
        terms=extras+[(len(msg),a) for a,msg in packed.items()]
        print("graph",t,n,start,json.dumps(terms,separators=(',',':')),flush=True)
        prices=[]
        used=defaultdict(list)
        for mask in [*bits((1<<n)-1),(1<<n)-1]:
            qs=[queries[b.bit_length()-1] for b in bits(mask)]
            req=pack('>H',len(qs))+b''.join(request(lex,q.decode()) for q in qs)
            pick=tuple(a for a in packed if a&mask)
            price=62+len(req)+sum(len(packed[a]) for a in pick)
            assert price==64+2*len(qs)+sum(v for v,a in terms if a&mask)
            prices.append(price)
            used[pick].extend(qs)
        decoded={}
        for pick,qs in used.items():
            msg=bytes([start])+b''.join(packed[a] for a in pick)
            table=dict(local[msg[0]])
            i=1
            while i<len(msg):
                packet,i=take(msg,i)
                assert packet[0]==msg[0]
                if packet not in decoded:
                    out=receive(packet)
                    decoded[packet]={k:out.get(k) for k in r.keys()|out.keys() if out.get(k)!=r.get(k)}
                for k,v in decoded[packet].items():
                    if v:table[k]=v
                    else:del table[k]
            assert i==len(msg)
            got=by_name(table)
            labels=reach(got,qs,w)
            assert labels==reach(T,qs,w) and all(got.get(z)==T.get(z) for z in labels)
        both.append(prices)
    price=list(map(min,zip(*both)))
    print(t,n,sum(price[:-1])/n,price[-1],dict(w),flush=True)
if __name__=='__main__':
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        try:packets(t,f)
        except OverflowError as er:print(t,'abstain',er,flush=True)
