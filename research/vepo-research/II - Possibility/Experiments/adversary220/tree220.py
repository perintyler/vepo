from learn220 import *
class Tree(Trial):
    def check(self,J):
        nodes=[]
        seen={}
        w=self.w
        def intern(pair):
            if pair not in seen:
                seen[pair]=len(nodes)
                nodes.append(pair)
            return seen[pair]
        def choose(D,H,left):
            w.charge("tree",1,200000)
            allowed=(1<<len(self.B))-1
            trail=[]
            while allowed:
                j=next(bits(allowed)).bit_length()-1
                for k in range(len(self.B)):
                    if k==j:continue
                    m=adversary(D,H,self.P[j,k],w)
                    if m is not None:
                        c=self.code(m)
                        r=self.winners(c)
                        assert not r>>j&1
                        trail.append((c,j,k,m))
                        allowed&=r
                        break
                else:return intern((-1,j))
            varying=union(c^trail[0][0] for c,*_ in trail)&left
            if not varying:
                self.failed=[(c&J,j,k,self.record(j,m,J))for c,j,k,m in trail]
                return None
            def score(b):
                i=b.bit_length()-1
                p=self.labels[i]
                return (min(2,(p&D).bit_count()),(p&D).bit_count(),max(abs(self.P[j,k].get(p,0))for _,j,k,m in trail),-i)
            b=max(bits(varying),key=score)
            i=b.bit_length()-1
            p=self.labels[i]
            zero=choose(D&~p,H,left^b)
            if zero is None:return
            one=choose(D,H|{p},left^b)
            if one is None:return
            return zero if zero==one else intern((i,zero,one))
        r=choose(self.U,set(),J)
        if r is None:return None,self.failed
        return [r,nodes],[]

if __name__=='__main__':
 for t,n,g,R,C in fixtures():
    if t!='513':continue
    w=Work()
    try:learn(Tree(n,g,R,w),w)
    except OverflowError as exc:print('stop',repr(exc),w)
