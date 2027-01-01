from itertools import product
def inspect(ms,A,B,d):
    patterns={}
    for bits in product(range(2),repeat=A+len(ms)+B):
        word=tuple(c for s,b in zip((0,)*A+ms+(0,)*B,bits) for c in ((0,b) if s else ((0,) if b else (0,0))))
        if len(word)==2*(A+B+len(ms))-d:
            patterns.setdefault(word,set()).add((sum(bits[:A]),sum(bits[-B:])))
    return patterns

def statistics(P,A,B):
    both=extra=corner=0
    for pairs in P.values():
        if any(i<A and j<B for i,j in pairs):continue
        if pairs=={(A,B)}:
            corner+=1
        elif any(i<A for i,j in pairs) and any(j<B for i,j in pairs):
            if (0,B) in pairs and (A,0) in pairs:
                both+=1
            else:
                extra+=1
    return both,extra,corner

if __name__=="__main__":
    for n in range(7):
        for ms in product(range(2),repeat=n):
            for A,B in product(range(1,3),repeat=2):
                for d in range(A+B,A+B+ms.count(0)+1):
                    p=inspect(ms,A,B,d)
                    a,b,c=statistics(p,A,B)
                    if b==c and b:
                        print(ms,A,B,d,a,b,c)
                        print(p)
                        raise SystemExit

