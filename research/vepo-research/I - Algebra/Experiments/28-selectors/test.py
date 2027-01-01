from itertools import product
selectors={(0,1),(2,3),(4,5)}
cases=[]
for a,b in product([1,2],[3,4]):
    word=(0,a,b,5)
    chosen=selectors.intersection(zip(word,word[1:]))
    assert chosen
    cases.append(chosen)
    print(word,sorted(chosen))
for s in selectors:
    assert {s} in cases
for flags in product(range(2),repeat=3):
    true=set(s for s,f in zip(sorted(selectors),flags) if f)
    uncovered=sum(case<=true for case in cases)
    assert bool(uncovered)==any(flags)
    assert uncovered==sum(flags)+flags[0]*flags[2]
    print(flags,uncovered)
