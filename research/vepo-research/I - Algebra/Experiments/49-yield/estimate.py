from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
import heapq

class Family:
    def __init__(self,menus,length):
        self.menus=[Counter() for _ in menus]
        for row,menu in zip(self.menus,menus):
            for word,weight in menu:
                if type(word)!=bytes or type(weight)!=int or weight<=0:
                    raise ValueError('expected positive weights and bytes')
                row[word]+=weight
        self.L=length
        self.tail=[Counter() for _ in range(len(menus)+1)]
        self.tail[-1][0]=1
        for i in reversed(range(len(menus))):
            for word,weight in self.menus[i].items():
                for h,mass in self.tail[i+1].items():
                    if h+len(word)<=length:
                        self.tail[i][h+len(word)]+=weight*mass
        self.total=self.tail[0][length]
        if not self.total:
            raise ValueError('empty conditional support')

    def close(self,seeds,remaining,work):
        out=Counter()
        pending=Counter()
        for (i,word,pos),wt in seeds.items():
            if pos<len(word) or i==len(self.menus):
                out[i,word,pos]+=wt
            else:
                pending[i]+=wt
        q=list(pending)
        heapq.heapify(q)
        while q:
            i=heapq.heappop(q)
            count=pending.pop(i)
            for word,weight in self.menus[i].items():
                work['menu_edges']+=1
                if not self.tail[i+1][remaining-len(word)]:
                    continue
                if word or i+1==len(self.menus):
                    out[i+1,word,0]+=count*weight
                else:
                    if i+1 not in pending:
                        heapq.heappush(q,i+1)
                    pending[i+1]+=count*weight
        return out

    def children(self,states,length,work):
        groups=defaultdict(Counter)
        mass=Counter()
        for (i,word,pos),wt in states.items():
            c=word[pos]
            mass[c]+=wt*self.tail[i][length-len(word)+pos]
            groups[c][i,word,pos+1]+=wt
            work['byte_edges']+=1
        return [(mass[c],group) for c,group in groups.items()]

def estimate(F,m,k,work,jump=True):
    if type(m)!=int or m<1 or type(k)!=int or k<1:
        raise ValueError('positive integer draws and reciprocal tolerance required')
    W=F.total
    if m==1:
        return Fraction(1),Fraction(1)
    Q=1<<(16*m*W*k).bit_length()
    @lru_cache(maxsize=None)
    def single(w):
        # Enclose the no-hit probability by rounded binary powering.
        a=(W-w)*Q
        lo,hi=a//W,(a+W-1)//W
        l=h=Q
        for bit in bin(m)[2:]:
            l,h=l*l//Q,(h*h+Q-1)//Q
            if bit=='1':
                l,h=l*lo//Q,(h*hi+Q-1)//Q
            work['power_bits']+=1
        return Q-h,Q-l
    scale=W*W*Q
    lower=upper=0
    stack=[(W,F.L,{(0,b'',0):1})]
    while stack:
        w,length,states=stack.pop()
        work['prefix']+=1
        assert work['prefix']<=3000000
        if not length or w==1:
            l,h=single(w)
            lower+=l*W*W
            upper+=h*W*W
            work['resolved']+=1
        elif m*w*k<=W:
            high=m*w*W
            lower+=(high-m*(m-1)//2*w*w)*Q
            upper+=high*Q
            work['pruned']+=1
        else:
            states=F.close(states,length,work)
            if jump and len(states)==1:
                (i,word,pos),wt=next(iter(states.items()))
                run=len(word)-pos
                assert run>0
                stack.append((w,length-run,{(i,b'',0):wt}))
                work['jump_bytes']+=run
                continue
            children=F.children(states,length,work)
            assert sum(x for x,_ in children)==w
            for x,row in children:
                stack.append((x,length-1,row))
    assert 0<lower<=upper and k*upper<=(k+1)*lower
    return Fraction(lower,scale),Fraction(upper,scale)
