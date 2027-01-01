from image871 import *
from itertools import groupby
E=Path(__file__).parent

def enumerate_rows(bits,ext,local,W,w):
    keys=bits+ext
    idx={i:1<<j for j,i in enumerate(keys)}
    clauses=[(sum(idx[i] for i in p|t),sum(idx[i] for i in n)) for n,p,t in local]
    def visit(pos,neg,rows):
        w.charge('live',1)
        while True:
            units=pos|neg
            new=[]
            for a,b in rows:
                w.charge('literal',a.bit_count()+b.bit_count())
                if a&pos or b&neg:continue
                a&=~neg;b&=~pos
                if not a|b:return
                if (a|b).bit_count()==1:
                    pos|=a;neg|=b
                else:new.append((a,b))
            rows=new
            if pos|neg==units:break
        free=(1<<len(keys))-1-pos-neg
        if not free:
            w.charge('valid',1,100000)
            w.charge('weight',len(bits))
            yield pos>>len(bits),sum(W[i] for j,i in enumerate(bits) if pos>>j&1),pos&((1<<len(bits))-1)
            return
        bit=free&-free
        yield from visit(pos|bit,neg,rows)
        yield from visit(pos,neg|bit,rows)
    yield from visit(0,0,clauses)

def postings(n,rows,w):
    width=(len(rows)+63)//64
    w.charge('retained',width*(n+1),1000000)
    w.charge('transpose',n*len(rows))
    cols=[bytearray(width*8) for i in range(n)]
    for j,mask in enumerate(rows):
        for i in range(n):
            if not mask>>i&1:cols[i][j>>3]|=1<<(j&7)
    return width,(1<<len(rows))-1,[int.from_bytes(c,'little') for c in cols]

def contains(idx,missing,w):
    for width,initial,cols in idx.values():
        cur=initial
        for i in missing:
            w.charge('words',width)
            cur&=cols[i]
            if not cur:break
        if cur:return True
    return False

def sparse(bits,local,W,k,w):
    ext=scope(local)
    allrows=sorted(enumerate_rows(bits,ext,local,W,w))
    for e,panel in groupby(allrows,lambda t:t[0]):
        index={}
        for d,group in groupby(panel,lambda t:t[1]):
            index={p:x for p,x in index.items() if d-k<=p<d}
            added=[]
            for _,_,mask in group:
                missing=[j for j in range(len(bits)) if not mask>>j&1]
                if not mask or contains(index,missing,w):
                    added.append(mask)
                else:continue
                yield mask|(e<<len(bits))
            if added:index[d]=postings(len(bits),added,w)

def test(bits,local,W,k,out,expected=None):
    w=out['bdd']=Budget()
    t=out['sparse']=Budget()
    dd,seq,static=build(bits,local,W,k,w)
    count=dd.count(static)
    reachable=dd.count(seq[-1])
    out.update(valid=count,reachable=reachable,nodes=len(dd.nodes),memo=len(dd.memo),
               bits=len(bits),ext=len(scope(local)),height=len(seq)-1)
    if expected is not None:assert count==reachable==expected
    if count>100000:
        out['declined']=True
        return
    seen=set()
    verify=Budget()
    for mask in sparse(bits,local,W,k,t):
        state={v for j,v in enumerate(dd.ids) if mask>>j&1}
        assert dd.match(seq[-1],state)
        assert mask not in seen
        seen.add(mask)
    assert len(seen)==reachable and t['valid']==count

def hub(n):
    W=dict.fromkeys(range(1,n+3),1)
    local=[]
    for i in range(3,n+3):
        local.extend([({1,2},{i},set()),({i},{1,2},set())])
    assert len(components(W,[(r,a) for r,a,_ in local],Budget()))==1
    return W,local

if __name__=='__main__':
    for row,A,C,H,K,cap,G,rules,W,pins,w in inputs():
        for block in components(W,rules,w):
            if sum(W[i] for i in block)<=cap:continue
            for sign,part in zip([1,-1],contexts(block,rules,w)):
                out=dict(key=row['key'],sign=sign)
                test(sorted(block),part,W,cap,out)
                print(json.dumps(out,sort_keys=True),flush=True)
    for n in (4,10,14,40,64):
        W,local=hub(n)
        out=dict(key='hub',n=n)
        try:test(sorted(W),local,W,1,out,(1<<(n+1))+2)
        except OverflowError as exc:out['unknown']=str(exc)
        print(json.dumps(out,sort_keys=True),flush=True)
