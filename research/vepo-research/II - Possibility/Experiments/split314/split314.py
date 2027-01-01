from weight313 import *
import lazy302
from unittest.mock import patch
def separated(events):
    def compile314(*args):
        text,names,ev,fixed,R,decode=compile302(*args)
        rows=[text]
        for k,(a,b)in enumerate(events):
            X=['s%d_%d'%(k,i)for i in range(len(ev))]
            rows.extend('(declare-const '+x+' Bool)'for x in X)
            rows.extend('(assert (=> '+X[i]+' '+X[j]+'))'for i,j in sorted(fixed))
            rows.extend('(assert (=> (and '+r+' '+X[i]+') '+X[j]+'))'for (i,j),r in sorted(R.items()))
            rows.append('(assert (xor '+X[ev.index(a)]+' '+X[ev.index(b)]+'))')
        return '\n'.join(rows),names,ev,fixed,R,decode
    return compile314
def run314(path,C,limits,D,k,w,events):
    with patch.object(lazy302,'compile302',separated(events)):
        status,Q=solve302(path,C,limits,D,k,w)
    if Q:
        times=defaultdict(list)
        for j,row in enumerate(Q):
            for p in {path[i]for i in row}:times[p].append(j)
        assert all(times[a][i]!=times[b][j]for (a,i),(b,j)in events)
    return status,Q
if __name__=='__main__':
    D,path,B,C,F,cores=load310(sys.argv[1])
    V=options310(path,C,F,cores,Work())
    for j,u in enumerate(V):
        w=Work()
        limits=counts(path,u,131)
        Z,why=domain(path,C,limits,8,w)
        assert Z
        print("profile",j,why)
        try:
            status,Q=run314(path,C,limits,Z,8,w,[((17,1),(104,1))])
        except OverflowError as e:
            print("limit",e,w)
            continue
        if Q:
            _,A=assigned(path,Q)
            sizes,G=necessary(path,B,C,limits,A,w)
            measure(sizes,G)
            times=defaultdict(int)
            costs=[]
            for row in Q:
                files={path[i]for i in row}
                costs.append(sum(sizes[p,times[p]]for p in files))
                for p in files:times[p]+=1
            print("peak",max(costs),sum(costs))
            (Path(sys.argv[2])/f'steps{j}.json').write_text(json.dumps(Q))
