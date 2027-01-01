from couple845 import load
def plan(X):
    lo,hi=min(X),max(X)
    def ends(t):
        ids=sorted(i for i,(n,s) in X.items() if s==t)
        return min((a-lo+1+hi-b+1,t,a,b,ids) for a,b in zip([lo-1]+ids,ids+[hi+1]))
    return min(ends(0),ends(1))
if __name__=='__main__':
    for (k,t,j),X in sorted(load().items()):
        if t in ['base','provider'] and j==0:
            s,v,a,b,ids=plan(X)
            print(k,t,min(X),max(X),s,v,a,b,len(ids),ids[:12],ids[-5:])
