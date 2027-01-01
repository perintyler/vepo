from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb

states = batches = comparisons = worlds_checked = 0

def partitions(t):
    if not t:
        yield ()
    for i in range(1,t+1):
        for tail in partitions(t-i):
            yield (i,)+tail

def families(n):
    masks = range(1<<n)
    if n < 4:
        # All hereditary target families containing singletons.
        rest = [m for m in masks if m.bit_count()>1]
        for z in range(1<<len(rest)):
            legal = tuple(m for m in masks if m.bit_count()<=1 or z>>rest.index(m)&1)
            if all(x in legal for m in legal for x in masks if x&m==x):
                yield legal
    else:
        edges = [m for m in masks if m.bit_count()==2]
        for z in range(1<<len(edges)):
            yield tuple(m for m in masks if not any(z>>i&1 and m&e==e
                                                     for i,e in enumerate(edges)))

def check(n,legal):
    global comparisons
    pool=(1<<n)-1
    worlds=tuple(x for x in product("01U",repeat=n) if x.count("U")<=1)
    def answer(x,m):
        observed="".join(y for i,y in enumerate(x) if m>>i&1)
        return "!" if "U" in observed else observed
    tape={m:tuple(answer(x,m) for x in worlds) for m in legal}

    @cache
    def literal(possible,widths):
        global states,batches
        states+=1
        assert states<=2_000_000
        if len(possible)<2: return True
        if not widths: return False
        for tests in combinations_with_replacement(legal,widths[0]):
            batches+=1
            groups={}
            for i in possible:
                key=tuple(tape[m][i] for m in tests)
                groups.setdefault(key,[]).append(i)
            if all(literal(tuple(g),widths[1:]) for g in groups.values()):
                return True
        return False

    @cache
    def reduced(left,candidates,absent,widths):
        if not left or (not absent and left==candidates and left.bit_count()==1):
            return True
        if not widths: return False
        for tests in combinations_with_replacement([m for m in legal if m&left==m],widths[0]):
            outcomes = {tuple(bool(m & u) for m in tests)
                        for u in [1<<i for i in range(n) if candidates>>i&1]+([0] if absent else [])}
            for flags in outcomes:
                new,possible=left,candidates
                for m,lost in zip(tests,flags):
                    if lost: possible &= m
                    else:
                        new &= ~m
                        possible &= ~m
                if not reduced(new,possible,absent and not any(flags),widths[1:]):
                    break
            else: return True
        return False
    for budget in range(5):
        for widths in partitions(budget):
            answer=literal(tuple(range(len(worlds))),widths)
            assert answer==reduced(pool,pool,True,widths),(legal,widths)
            comparisons+=1
            if len(legal)==1<<n:
                cap=(1<<(budget-widths[-1]))*comb(widths[-1],widths[-1]//2) if widths else 0
                assert answer==(n<=cap),(n,widths,cap)
            if len(widths)==1:
                def separates(columns):
                    return all(any(m>>j&1 and not m&i for m in columns)
                               for i in [0]+[1<<k for k in range(n)]
                               for j in range(n) if i!=1<<j)
                assert answer==any(map(separates,combinations_with_replacement(legal,budget)))
    literal.cache_clear()
    reduced.cache_clear()

def construct(s,w):
    global worlds_checked
    layer=[m for m in range(1<<w) if m.bit_count()==w//2]
    if w==1: layer=[1]
    n=(1<<s)*len(layer)
    if n>256: return
    indices=set(range(n))
    for u in [None]+list(range(n)):
        pending=indices.copy()
        seen=0
        def run(group):
            if u in group: return 1
            pending.difference_update(group)
            return 0
        for i in range(s):
            seen|=run({j for j in indices if (j//len(layer))>>i&1})<<i
        winners={j for j in indices if j//len(layer)==seen}
        outsiders=pending-winners
        assert seen or not outsiders
        code={j:layer[j%len(layer)] if w!=1 or not seen else 0 for j in winners}
        final=sum(run(outsiders|{j for j in winners if code[j]>>i&1})<<i for i in range(w))
        predicted=next((j for j,c in code.items() if c==final),None)
        assert predicted==u and pending==({u} if u!=None else set())
        worlds_checked+=1

if __name__=="__main__":
    if not __debug__: raise RuntimeError
    for n in range(1,5):
        for legal in families(n):
            check(n,legal)
        print(n,"cumulative",comparisons,states,batches,flush=True)
    for s in range(9):
        for w in range(1,11):
            construct(s,w)
    print("code traces",worlds_checked)
