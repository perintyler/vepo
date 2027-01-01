from bridge849 import solve,recover,prune,insert,Budget as Parent
class Budget(Parent):
    def charge(self,key,n,limit=40000000):
        super().charge(key,n,min(180000,limit) if key=='memo' else limit)
from couple845 import cases,groupby,Path,json
import gc
E=Path(__file__).parent
if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'joint846/main.log').read_text().splitlines())}
    baseline={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'radius848/safe.log').read_text().splitlines())}
    for key,g in groupby(cases(),lambda x:x[0]):
        (_,_,args),(_,_,new)=g
        x,B,F,_,K=args
        for tag,H in [('base',B),('provider',F)]:
            out=dict(key=key,tag=tag)
            for label in ['visible','physical']:
                gc.collect()
                w=out[label+'Work']=Budget()
                try:out[label]=solve(x,new[0],B,H,K,label=='physical',w)
                except OverflowError as exc:out[label+'Unknown']=str(exc)
                if label in out:
                    z=out[label]
                    try:recover(x,new[0],B,H,K,label=='physical',z)
                    except OverflowError as exc:z['unknown']=str(exc)
                    prev=baseline[key,tag].get(label)
                    if prev:assert prev['front']==list(map(list,z['front']))
            print(json.dumps(out,sort_keys=True),flush=True)
            r=prior[key,tag]
            if 'visible' in out:
                if 'joint' in r:assert out['visible']['radius']==min(max(i,j) for i,j,n in r['joint'])
                if 'joint' in r:
                    row={}
                    for i,j,n in r['joint']:insert(row,i,j,0)
                    assert out['visible']['front']==[(i,j) for i,j,m in prune(row,Budget())]
                if 'physical' in out:assert out['visible']['radius']<=out['physical']['radius']<=out['visible']['radius']+out['visible'].get('gap',len(x))
