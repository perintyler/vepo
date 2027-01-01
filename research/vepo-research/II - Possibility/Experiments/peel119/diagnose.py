from peel import *
from moves import Layout,improve
from guarded_reach import labels
if __name__=='__main__':
    f=Data(loadgraph('192'))
    t=Layout(f)
    for a,b in Counter(zip(f.a,f.b)).most_common(12):print(labels(a[0]),labels(a[1]),b)
    for p in [t.bridge(t.U),t.bridge(0)]:
        for step in range(32):
            costs=list(map(f.cost,p))
            print(step,max(costs),sum(costs),[i for i,v in enumerate(costs) if v==max(costs)])
            q=improve(t,p)
            if q is None:break
            p=q
        print([labels(x^y)[0] for x,y in zip(p,p[1:])])
    print(t.w)
