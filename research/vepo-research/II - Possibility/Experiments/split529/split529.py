from count528 import *
from hashlib import sha256

def inputs(static):
    import count528
    path=Path(count528.__file__).with_name('domain.log')
    assert sha256(path.read_bytes()).hexdigest()=='83d2ef38e319dbed3a86abd9a09e9e2c917d2458578030f6f7d7444b9c648c01'
    O,H,R,A,M=encode(*data(),static)
    return O,R

def components(R,w):
    index=defaultdict(list)
    for k,r in enumerate(R):
        for i in r:index[abs(i)].append(k)
    done=set()
    for k,r in enumerate(R):
        if k in done:continue
        chunk=set()
        stack=[k]
        rows=[]
        while stack:
            j=stack.pop()
            if j in done:continue
            done.add(j)
            rows.append(R[j])
            for t in R[j]:
                i=abs(t)
                if i not in chunk:
                    chunk.add(i)
                    stack.extend(index[i])
        yield chunk,tuple(sorted(rows))

def solve(O,C,w):
    memo={}
    def simplify(R,Y,assign):
        fixed=set()
        while True:
            if assign:
                if any(-i in assign for i in assign):return 0
                fixed.update(map(abs,assign))
                w.charge('reduce',len(R))
                R={tuple(i for i in c if -i not in assign) for c in R if not assign.intersection(c)}
            if () in R:return 0
            seen={i for c in R for i in c}
            w.charge('seen',len(seen))
            assign={r[0] for r in R if len(r)==1}
            assign.update(i for i in seen if abs(i) not in O and -i not in seen)
            if not assign:break
        live=set(map(abs,seen))&O
        z=1<<len(Y-fixed-live)
        w.charge('split',len(R))
        for V,r in components(list(R),w):
            z*=branch(r,V)
            if not z:break
        return z
    def branch(R,V):
        if R in memo:
            w['hit']+=1
            return memo[R]
        w.charge('nodes',1,400000)
        w.charge('rows',len(R),2000000)
        Y=V&O
        score=Counter()
        for c in R:
            for i in c:score[abs(i)]+=max(1,24//len(c))
        j=max(Y or V,key=lambda i:(score[i],-i))
        if w['nodes']<16:print('branch',j,len(Y),len(V),len(R))
        a=simplify(R,Y,{j})
        b=0 if not Y and a else simplify(R,Y,{-j})
        z=a+b
        memo[R]=z
        return z
    return simplify(set(C),O,set())

def main():
    for static in [True,False]:
        O,C=inputs(static)
        w=Work()
        try:
            result=solve(O,C,w)
            print('count',static,result.bit_length(),result)
        except OverflowError as e:print('abort',static,e)
        finally:print(dict(w))
if __name__=='__main__':main()
