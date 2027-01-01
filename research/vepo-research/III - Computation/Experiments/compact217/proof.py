from collections import Counter

def norm(q,u):
    a,b,c,z,y,e=u
    return a,b,c,86 if q<165 and 86<=z<=89 else z,y,e

class Proof:
    def __init__(self,docs,shift):
        assert all(d and min(d)>0 and max(d)<128 for d in docs.values())
        assert len({(len(d),tuple(i for i,b in enumerate(d) if b==10)) for d in docs.values()})==1
        self.docs={i:d+b'\0' for i,d in docs.items()}
        self.shift=shift
        self.C=Counter()
        self.tree={}
        self.reps={}
    def key(self,q,p):
        return q if self.shift else (q,p)
    def add(self,g):
        assert g['ok']
        i=g['i']
        W=[]
        for x in g['row'].split('\t')[0].split():
            if not x[0].isdigit():continue
            q,p,t,m,r,z,y,e=map(int,x.split(','))
            assert 0<=p<=t<=r<len(self.docs[i]) and (m>=0)==bool(y)
            v=(t-p,m-p if m>=0 else -1,r-p,z,y,e)
            a=self.tree.setdefault(self.key(q,p),{})
            for c in self.docs[i][p:r+1]:
                self.C['put']+=1
                assert None not in a
                if c not in a:
                    a[c]={}
                    self.C['edges']+=1
                a=a[c]
            if not a:
                a[None]=v
                self.C['leaves']+=1
            assert a=={None:v}
            W.append((q,p,norm(q,v)))
        assert W
        j=self.reps.setdefault(tuple(W),(g['issue'],i))
        assert j[0]==g['issue']
    def match(self,j):
        for W,result in self.reps.items():
            self.C['attempt']+=1
            for q,p,u in W:
                self.C['calls']+=1
                a=self.tree.get(self.key(q,p))
                while a is not None and None not in a:
                    assert self.C['bytes']<5000000
                    self.C['bytes']+=1
                    a=a.get(self.docs[j][p])
                    p+=1
                if a is None:
                    self.C['miss']+=1
                    break
                if norm(q,a[None])!=u:
                    self.C['different']+=1
                    break
            else:return result
        return None
