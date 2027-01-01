from visit_route import *
from temporal286 import read
import sys
def main(folder):
    base=Path(__file__).parent.parent
    for r in "mod294 order295 regroup296 ports297 attain298 strict299 choices300 three301 lazy302 bytes303 route304 whole305 roots306 detached307 prefix308 forest309 layer310 repair311".split():
        f=base/r
        h=sha256((f/'EVIDENCE.sha256').read_bytes()).hexdigest()
        assert h in (f/'FREEZE').read_text()
        if 'Evidence '+h+'.'not in (f/'REPORT.md').read_text():print("field",r,h)
    D=read(folder)
    raw=(base/'repair311'/'route0.json').read_bytes()
    assert sha256(raw).hexdigest()=='1175438ed6a0821a7e4108c363e5a1f44bd02f46db69e1b4780fc1cb04b2b86e'
    X=[]
    replay(*D,json.loads(raw),Work(),X.append)
    final=[(len(b),p)for p,b in X[-1].items()if b!=X[0][p]]
    costs=[sorted([(len(b),p) for p,b in y.items()if x[p]!=b],reverse=True)for x,y in zip(X,X[1:])]
    print('final',sorted(final,reverse=True)[:6],(sum(b for b,p in final)+20)//21)
    for k,row in enumerate(costs):
        print('batch',k+1,len(row),sum(b for b,p in row),row[:2])
    print("peak",max(costs,key=lambda r:sum(b for b,p in r)))
if __name__=='__main__':main(sys.argv[1])
