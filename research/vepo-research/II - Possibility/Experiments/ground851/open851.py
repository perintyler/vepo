from main850 import Budget,cases,json,Path
from runs850 import solve,recover,elimination_order
from unittest.mock import patch
from effect_spectrum import Budget as Original
from cert851 import transfer
import sys
def run(mode):
    xs=[a for k,j,a in cases() if k==143]
    (x,B,F,D,K),(y,*_)=xs
    delay=0 if mode=='low' else 2
    w=Budget() if mode=='low' else Original()
    out=dict(mode=mode,work=w)
    with patch("runs850.elimination_order",lambda r,v,p,m,d:elimination_order(r,v,p,m,delay)):
        try:
            z=out['visible']=solve(x,y,B,F,K,False,w)
            recover(x,y,B,F,K,False,z)
            assert transfer(xs[0],y,z)==[0,0]
        except OverflowError as e:out['unknown']=str(e)
    return out
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),sort_keys=True))
