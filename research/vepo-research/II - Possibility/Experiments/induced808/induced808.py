from rescue807 import *
E=Path(__file__).parent

def local(group,clauses,cols,w):
    m=len(group)
    if m>512:raise OverflowError("dimension")
    ix={i:k for k,i in enumerate(group)}
    edge=[0]*m
    force=[[0,0] for _ in range(2*m)]
    w.charge('scan',len(clauses))
    for i,s,j,t in clauses:
        if i in ix:
            a,b=ix[i],ix[j]
            edge[a]|=1<<b
            edge[b]|=1<<a
            force[2*a+s][1-t]|=1<<b
            force[2*b+t][1-s]|=1<<a
    k=len(cols[group[0]])
    zero=(0,)*k
    memo={0:{zero:1}}
    def bits(mask):
        while mask:
            b=mask&-mask
            yield b.bit_length()-1
            mask-=b
    def add(table,key,n):
        if key not in table:
            if len(table)>=250000:raise OverflowError("frontier")
            w.charge('slots',1,2000000)
        table[key]=bounded(table.get(key,0)+n)

    def visit(mask,depth):
        if mask in memo:
            w.charge('reuse',1)
            return memo[mask]
        if depth>250:raise OverflowError("depth")
        w.charge("memo",1,200000)
        w.charge("graph",mask.bit_count()*2)
        unseen=mask
        pieces=[]
        while unseen:
            todo=unseen&-unseen
            part=0
            while todo:
                bit=todo&-todo
                part|=bit;unseen-=bit
                todo=(todo|edge[bit.bit_length()-1])&unseen
            pieces.append(part)
        if len(pieces)>1:
            w.charge('pieceslocal',len(pieces))
            vals=sorted([visit(part,depth+1) for part in pieces],key=len)
            row=vals[0]
            for other in vals[1:]:
                joined={}
                w.charge('joins',len(row)*len(other)*(k+1))
                for a,x in row.items():
                    for b,y in other.items():
                        add(joined,tuple(v+t for v,t in zip(a,b)),x*y)
                row=joined
        else:
            idx=max(bits(mask),key=lambda i:(edge[i]&mask).bit_count())
            row={}
            for value in (0,1):
                given=[0,0]
                todo=[0,0];todo[value]=1<<idx
                while any(todo):
                    s=int(bool(todo[1]))
                    bit=todo[s]&-todo[s];todo[s]-=bit
                    if given[1-s]&bit:break
                    if given[s]&bit:continue
                    given[s]|=bit
                    w.charge('propagation',1)
                    a,b=force[2*(bit.bit_length()-1)+s]
                    todo[0]|=a&mask&~given[0]
                    todo[1]|=b&mask&~given[1]
                else:
                    rest=visit(mask&~(given[0]|given[1]),depth+1)
                    w.charge('offset',(len(rest)+given[1].bit_count())*(k+1))
                    change=[0]*k
                    for i in bits(given[1]):
                        for j,v in enumerate(cols[group[i]]):change[j]+=v
                    for key,n in rest.items():add(row,tuple(v+t for v,t in zip(key,change)),n)
        memo[mask]=row
        return row
    return visit((1<<m)-1,0)

def tables(ids,eqs,clauses,w):
    cols={i:tuple(row.get(i,0) for row,_ in eqs) for i in ids}
    alone=Counter()
    for group in components(ids,clauses):
        if len(group)==1:
            alone[cols[group[0]]]+=1
            continue
        yield local(group,clauses,cols,w)
    for col,k in alone.items():
        tab=Counter()
        for i in range(k+1):tab[tuple(v*i for v in col)]+=comb(k,i)
        yield tab

def solve(ids,eqs,clauses,w):
    tab=list(tables(ids,eqs,clauses,w))
    if not all(tab):return 0,0
    binary=1
    for t in tab:binary=bounded(binary*sum(t.values()))
    return binary,reduce_tables(tab,[b for _,b in eqs],w)

def aliases(eqs):
    out=set()
    for co,b in eqs:
        if len(co)==2:
            i,j=sorted(co)
            for s,t in product([0,1],repeat=2):
                if s*co[i]+t*co[j]!=b:out.add((i,s,j,t))
    return sorted(out)

if __name__=='__main__':
    for line in (E/'../transfer806/panel.log').read_text().splitlines():
        r=json.loads(line)
        if 'clauses' not in r:continue
        ids=r['labels']
        eqs=[({int(i):v for i,v in row.items()},b) for row,b in r['eqs']]
        out={k:r[k] for k in ('key','price','n')}
        for arm,cs in [('joint',r['clauses']),('affine',aliases(eqs))]:
            w=Budget()
            try:
                b,h=solve(ids,eqs,cs,w)
                if arm=='joint':
                    assert b==r.get('binary',b) and h==r.get('combined',h)
                    out['binary']=b
                else:assert h==r.get('hull',h)
                assert h>=r['n']
                out[arm]=h
            except OverflowError as e:out[arm+'error']=str(e)
            out[arm+'work']=w
        print(json.dumps(out,sort_keys=True))
