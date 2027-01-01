from support import *
from early import early,orders
def previous(Q):
    val,tab,first,tail,pi,slab,stride=early((8,8,3,8),orders()[0],Q)
    def simulate(D):
        T=[0]*4
        M=[(0,0)]*4
        queries=[]
        got=0
        f=2
        while True:
            a=tab[tuple(T),tuple(M)]
            if type(a)!=int: break
            p,n,ops=first[a]
            c,k=ops[T[a]]
            T[a]+=1
            x=ids[p,k]
            queries.append(x)
            if D&x: f-=1
            else:
                m=M[a]
                M[a]=m[0]+(c==1),m[1]+(c==2)
        e=20-sum(a)
        P=sum(queries)&~D
        for cap,(p,n,ops) in zip(a,first):
            got|=P&sum(ids[p,k] for c,k in ops if c<=cap)
        for (p,n,ops),policy in zip(tail,pi):
            t=h=0
            passes=0
            while True:
                act=policy[t,h][f*slab+e*stride+Q-len(queries)]
                if act!=2: break
                x=ids[p,ops[t][1]]
                queries.append(x)
                t+=1
                if D&x: h+=1; f-=1
                else: passes|=x
            if act:
                got|=passes
                if t>h: e-=ops[t-1][0]
        assert score(got)[0]>=val and score(got)[1]<=20
        return queries,got
    return simulate

def repair(Q):
    sim=previous(Q)
    path,allpass=sim(0)
    print('root',len(path),score(allpass),flush=True)
    w=Counter()
    bank=[]
    def add(x):
        if x is not None:
            assert winner(x)
            if x not in bank: bank.append(x)
            assert len(bank)<=2000
        return x
    def find(P,D):
        w['asks']+=1
        assert w['asks']<=30000 and not P&D
        for x in reversed(bank):
            if not x&D and (P|x).bit_count()<=Q-2:
                w['reuse']+=1
                return x
        return add(completion(P,D,Q-2,w))
    def test(P,D,S,order):
        if P.bit_count()+len(order)>Q-2: return
        repairs=[]
        for x in order:
            a=find(P,D|x)
            if a is None: return
            repairs.append(a)
            P|=x
        assert S&~P==0 and not D&S
        return order,S,repairs
    def peel(P,D,S):
        T=S&~P
        rev=[]
        while T:
            for x in bits(T):
                a=find(P|(T^x),D|x)
                if a is not None:
                    rev.append((x,a))
                    T^=x
                    break
            else:
                print('stuck',T.bit_count(),Counter(index[b.bit_length()-1][0] for b in bits(T)))
                return None
        return [x for x,a in rev[::-1]],S,[a for x,a in rev[::-1]]
    if winner(allpass): add(allpass)
    root=[]
    P=0
    for i,x in enumerate(path):
        if i!=3:
            P|=x
            continue
        alt,a=sim(x)
        print('previous',score(a),len(alt),P.bit_count(),a.bit_count())
        if winner(a): print('prev peel',bool(peel(P,x,a)))
        assert alt[:i+1]==path[:i+1]
        out=None
        if winner(a):
            add(a)
            out=test(P,x,a,[z for z in alt[i+1:] if z&a])
        if out is None:
            w['second']+=1
            S=add(completion(P,x,Q-2,w))
            if S is not None: out=peel(P,x,S)
        if out is None:
            print('unresolved',i,index[x.bit_length()-1],w,flush=True)
            w['missing']+=1
        root.append(out)
        P|=x
    print('summary',Q,len(bank),w,flush=True)
    if winner(allpass) and all(root):
        return path,allpass,root
if __name__=='__main__':
    for q in [88]:
        solution=repair(q)
        if solution: Path(f'tree{q}.json').write_text(json.dumps(solution)+'\n')
