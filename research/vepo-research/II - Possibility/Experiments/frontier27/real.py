from pathlib import Path
import json,sys
path=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(path/'menus26'))
from measure import frames,from_edges,residual,certify,Work,ranked
from menus import Menu
from frontier import *

def main():
    work=Work(max_subproblems=100,max_visits=20000000)
    profiles={}
    checks=visits=0
    old=json.loads((path/'menus26'/'results.json').read_bytes())
    for name,f,g in frames():
        n=len(g)
        graph,_=from_edges(f,n)
        assert not residual(f,graph)
        up=list(graph.values())
        for how in (['global','anchor','frozen'] if name=='relative' else ['global','anchor']):
            off=16528350247886459560174 if how=='frozen' else 0
            anchor=ranked(g,f,work=work)[0][1] if how=='anchor' else None
            st=Stats()
            try: res=solve(g,up,anchor,off,stats=st)
            except OverflowError as ex:
                print(name,how,'capped',ex,st,flush=True)
                continue
            for k,(v,c,w) in enumerate(res):
                if visits+len(f)>5000000 or checks>=20000: raise OverflowError('cert')
                visits+=len(f)
                checks+=1
                l=w&((1<<n)-1)
                h=w>>n
                assert (l^h).bit_count()==k and c>=1 and not off&h
                if anchor!=None: assert not l&~anchor and not anchor&~h
                certify(Menu(l,h,v,v),f,g,0)
            pareto,hull=shape(res)
            gap=sorted(set(pareto)-set(hull))
            print(name,how,'width',len(res)-1,'pareto',len(pareto),'unsupported',len(gap),gap[:5],st,flush=True)
            profiles[name,how]=res
            if how!='frozen':
                for tag,price,x,m in old:
                    if tag==name and x==anchor:
                        winner=max((val+k*price,k,-w) for k,(val,cnt,w) in enumerate(res))
                        assert winner==(m['reward'],(m['high']^m['low']).bit_count(),-((m['high']<<n)|m['low']))
            elif how=='frozen':
                assert res[-1][0]==4696 and len(res)==37
    print('certifications',checks,visits,'flow',work.subproblems,work.arc_visits)
    Path(sys.argv[2]).write_text(json.dumps([[k,h,res] for (k,h),res in profiles.items()])+'\n')
if __name__=='__main__': main()
