from headrun615 import *
from fractions import Fraction
data=instance()
V,C,H,L,N,K,n=data
weights=next(w for name,w,_,_ in queries(H,L,N) if name=='signed0')
for name,g,on,off,price in [('old',{j:K[j][4] for j in L},[],[],True),('new',{j:K[j][4] for j in N},[],[],True),('allnew',{},N,[],True),('allold',{},L,[],True),('pure',weights,[],[],False),('mixed',{j:10000*b for j,b in weights.items()},[],[],True),('forced',{},[199,1286],[1601],True),('fail',{},[199,243,924,1286,1601],[],True)]:
    if name not in {'pure','mixed'}:continue
    print('case',name)
    try:score,loss,x=solve(data,g,on,off,price)
    except (ValueError,OverflowError) as e:
        print('stop',name,type(e).__name__,str(e))
        continue
    if name in {'old','new'}:
        result=json.loads((Path(__file__).parent.parent/'auto611'/(name+'-native.log')).read_bytes())
        assert result['numerator']==loss and Fraction(result['objective'])==Fraction(score,n)
    if name=='pure':assert score==-902*n
    if name=='fail':raise AssertionError('impossible')
    print('ok',name,score,loss,hex(sum(1<<j for j,b in x.items() if b)))
