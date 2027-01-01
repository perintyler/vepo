from paths import *
from moves import Layout,improve
class Baseline(Layout):
    def use(self,k,n,limit=None):
        self.w[k]+=n
        if self.w[k]>(32000000 if k=='moves' else 40000000):raise OverflowError(k)
def local(tag):
    f,_,L=get(tag)
    p=plan(tag)
    pos={s:1<<i for i,s in enumerate(sorted(p['order']))}
    path=list(accumulate((pos[x] for x in p['order']),or_,initial=0))
    assert list(map(f.cost,path))==p['misses']
    t=Baseline(f)
    costs=[sum(p['misses'])]
    status='rounds'
    for _ in range(80):
        try:new=improve(t,path)
        except OverflowError as ex:
            status=str(ex)
            break
        if not new:
            status='opt1'
            break
        path=new
        assert max(map(f.cost,path))==L
        costs.append(sum(map(f.cost,path)))
        assert costs[-1]<costs[-2]
    return f,path,costs,status,t.w
if __name__=='__main__':
    for tag in cases:
        f,path,costs,status,w=local(tag)
        lb=sum(t[0] for t in json.loads((base/'bucket114'/(tag+'.json')).read_bytes())) if tag in tags else None
        print(tag,costs[0],costs[-1],round(1-costs[-1]/costs[0],4),lb,len(costs)-1,status,w,flush=True)
        print('path',tag,','.join(map(str,path)),flush=True)
