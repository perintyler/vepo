from ground620 import inputs,corpus,Work,Counter
from rust_observations import reader,parse,check_positions
K,parts,full,indexes,active,files=corpus()
M,active0,files0,imports,fields,calls=inputs()
assert K==M and active==active0 and files==files0
w=Work()
with reader() as binary:
    parsed=parse(binary,parts+full,w)
check_positions([ids for g in indexes for ids in g.values()],K,parsed,parsed[len(K):])
for j,row in enumerate(parsed[:len(K)]):
    for expected,types in [(imports,'DIRG'),(fields,'SEU')]:
        assert Counter(t for t in row if t[0] in types)==Counter((kind,l,h,k,tuple(s)) for kind,l,h,k,s in expected[j])
    assert Counter((t,k,n) for t,l,h,k,n in row if t in 'AC')==Counter(('A' if t=='D' else 'C',k,tuple(n)) for t,n,k in calls[j])
print('matched',dict(w))
