import windows635 as win
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import gc,difflib
E=Path(__file__).parent
def run():
    check=[]
    class Record(win.Translator):
        def __init__(self,*args):
            super().__init__(*args)
            t=self
            proof=[t.labels,t.source.order,t.source.dag.nodes[t.source.root],t.target.dag.nodes[t.target.root],t.decoder.order,t.decoder.seed,t.decoder.tests.nodes,t.decoder.roots,t.histogram]
            check.append((r,s,win.digest(proof),sorted(t.histogram.items())))
    win.Translator=Record
    out=StringIO()
    with redirect_stdout(out):
        counts=win.Counter()
        with win.reader() as binary:
            for r,s,old,new in win.cases():
                gc.collect()
                result=win.run(binary,r,s,old,new)
                print("verdict",r,s,result)
                counts[result]+=1
        print("summary",counts)
    saved=(E/'main.log').read_text()
    if saved!=out.getvalue():
        print('\n'.join(difflib.unified_diff(saved.splitlines(),out.getvalue().splitlines()))[:2000])
        raise ValueError("main replay")
    print("main replay",counts)
    lines=(E/'fixed.log').read_text().splitlines()
    for r,s,digest,H in check:
        expected=f'proof {r} {s} {digest} {H}'
        print('parity',r,s,digest,expected in lines)
if __name__=="__main__":run()
