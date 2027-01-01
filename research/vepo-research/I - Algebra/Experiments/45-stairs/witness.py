from stairs import stairs,Counter
from row_hint import certify
g={0:(1,),1:(),2:(4,5),3:(1,8),4:(),5:(6,),6:(7,),7:(1,),8:(9,),9:(0,10),10:(11,),11:(4,)}
for row in [(1,),()]:
    g[0]=row
    c=Counter()
    result=stairs(g,(2,3),{4},(1,1),c)
    print(row,result,c)
    assert bool(row)==bool(result)
    assert result==certify({v:g[v] for v in g if v!=4},(2,3),(1,1))
    print('initial and after attack',certify(g,(2,3),(1,1)),certify(g|{4:(0,)},(2,3),(1,1)))
