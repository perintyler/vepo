from pack621 import *
import choice621c as choice621
class Cutoff(Exception):pass
class Guard(choice621.Diagram):
    cap=None
    def make(self,k,lo,hi):
        if self.cap is not None and len(self.nodes)>=self.cap:raise Cutoff()
        return super().make(k,lo,hi)
    def trial(self,a,b):
        n=len(self.nodes)
        self.memo.clear()
        self.cap=min(n+4096,140000)
        try:r=self.combine(a,b)
        except Cutoff:
            self.work['rejected']+=1
            self.memo.clear()
            for key in self.nodes[n:]:del self.index[key]
            del self.nodes[n:]
            return None
        finally:self.cap=None
        if not r[0]:raise Infeasible()
        return r

def merge(diagram,edges,start):
    groups=pack(8)(diagram,edges,start)
    members={}
    def attach(edge):
        t,a=edge
        if t<2:return
        seen=set()
        active={t}
        mask=0
        while active:
            j=active.pop()
            if j in seen or j<2:continue
            seen.add(j)
            k,lo,hi=diagram.nodes[j]
            mask|=1<<(k-start)
            active.update((lo[0],hi[0]))
        diagram.work.charge('feature',len(seen))
        members[t]=mask,len(seen)
    fixed=sum(a for t,a in groups if t==1)
    pool={i:e for i,e in enumerate(groups) if e[0]>1}
    for e in pool.values():attach(e)
    banned=set()
    for turn in range(100):
        if len(diagram.nodes)>=139000:break
        best=None
        for i,(u,_) in pool.items():
            for j,(v,_) in pool.items():
                if i>=j or (i,j) in banned:continue
                diagram.work.charge('potential',1)
                a,n=members[u]
                b,m=members[v]
                share=(a&b).bit_count()
                if not share:continue
                rank=(share*100000//(a|b).bit_count(),-max(n,m),-n*m,i,j)
                if best is None or best<rank:best=rank
        if not best:break
        _,_,_,i,j=best
        e=diagram.trial(pool[i],pool[j])
        if not e:
            banned.add((i,j))
            continue
        del pool[i],pool[j]
        if e[0]==1:fixed+=e[1]
        else:
            attach(e)
            pool[len(groups)+turn]=e
        diagram.work['merged']+=1
    diagram.work['after_merge']=len(diagram.nodes)
    return [(1,fixed),*pool.values()]

def install(extra):
    mixed_callers.optimize=choice621.optimize
    choice621.layout=layout(extra)
    choice621.bundle=merge
    choice621.Diagram=Guard
if __name__=='__main__':
    for extra in [56,40]:
        install(extra)
        run([extra])
