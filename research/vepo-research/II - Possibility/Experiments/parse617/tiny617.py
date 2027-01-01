from pair617 import *
from price_pruning import refuted
from fractions import Fraction
B=Path(os.environ['BUILD'])
a=b'fn f(){g();}//'
b=b'fn f(){g();}'
fixtures=[a,b,a+b,a+b'\n'+b,b'fn f( {',b'fn f(){g::<i32>(2,3);}',b'fn g(x:i32){}']
F,err=syn(B,fixtures)
assert set(err)=={4} and len(F[2])==2 and len(F[3])==4
assert ('G',2,('g',)) in [(k,n,p) for k,_,_,n,p in F[5]]
assert ('D',1,('g',)) in [(k,n,p) for k,_,_,n,p in F[6]]
print('adversary',list(map(len,F)),err)
K,parts,full,indexes,active,files=corpus()
inv,R=instance()
assert K==inv.problem.chunks
n=inv.problem.a.total
fee=K[1597][4]*(n-2*K[1597][5])
assert fee>0
print('price',fee,n,fee/n)
source=K[1601][0]
V=inv.problem.a.source
for tag in ['new','allnew']:
    old=next(t for t in (here.parent/'physical615/suite.log').read_text().splitlines() if t.startswith('ok '+tag+' ')).split()
    new=next(t for t in (here/'pair.log').read_text().splitlines() if t.startswith('model '+tag+' False ')).split()
    before,after=int(old[4],16),int(new[3],16)
    assert before^after==1<<1879
    def image(z):
        mask=labels(K,{j:bool(z>>j&1) for j in V})
        return b''.join(parts[j] for j in range(len(K)) if mask[j] and K[j][0]==source)
    pair=[image(before),image(after)]
    rows,err=syn(B,pair)
    assert not err
    for j,row in enumerate(rows):
        positions=[(kind,lo,n) for kind,lo,hi,n,name in row if name==('decode_sealed_json',)]
        assert pair[j].count(b'decode_sealed_json')==len(positions)
        assert sum(k=='D' for k,l,n in positions)==j
        assert sum(k=='G' for k,l,n in positions)==4
        print('source',tag,j,sha256(pair[j]).hexdigest(),positions)
print('local',refuted(inv.clauses,[(-2209,1883,-735),(-2209,1883,-1871)],Work()))
