from game import *
def contingent(rows,Q,E,F):
    stride=Q+1
    slab=(E+1)*stride
    n=slab*(F+1)
    tail=[1]*n
    actions=[]
    count=0
    for p,free,ops in reversed(rows):
        # t probes in current row and h misses. Only f remaining failures allowed.
        after={}
        policy={}
        for t in range(len(ops),-1,-1):
            current={}
            for h in range(min(F,t)+1):
                target=[0]*((F-h+1)*slab)
                policy[t,h]=which=bytearray(len(target))
                c=ops[t-1][0] if t>h else 0
                for idx in range(len(target)):
                    f,a=divmod(idx,slab)
                    e,q=divmod(a,stride)
                    val=tail[idx]*free
                    if c<=e:
                        keep=tail[idx-stride*c]*(free+t-h)
                        if keep>val: val,which[idx]=keep,1
                    if t<len(ops) and q and ops[t][0]<=e:
                        query=after[h][idx-1]
                        if f: query=min(query,after[h+1][idx-slab-1])
                        if query>val: val,which[idx]=query,2
                    target[idx]=val
                count+=len(target)
                current[h]=target
            assert sum(map(len,current.values()))+sum(map(len,after.values()))+n<=50000
            after=current
        tail=after[0]
        actions.append(policy)
    assert count<=4000000
    return tail,actions[::-1],slab,stride,count

def orders():
    # prioritize initial short runs, process expensive backups last
    def first(r): return sum(c==1 for c,k in r[2])
    def second(r): return sum(c<=2 for c,k in r[2])
    return [sorters()[k] for k in (0,3)]+[
        lambda r:(r[1],first(r)<2,first(r),second(r),r[0]),
        lambda r:(r[1],first(r)<2,first(r),-second(r),r[0]),
        lambda r:(r[1],first(r)<2,-first(r),second(r),r[0]),
        lambda r:(r[1],first(r)<2,min(first(r),5),-second(r),r[0])]
if __name__=='__main__':
    B,rows=json.load(open('game.json'))
    for i,fn in enumerate(orders()):
        values,policy,slab,stride,count=contingent(sorted(rows,key=fn),96,20,2)
        print(i,count,flush=True)
        for f in range(3):
            offset=f*slab+20*stride
            print(f,next((q for q in range(97) if values[offset+q]>=10**12),None),values[offset+80:offset+87],flush=True)
