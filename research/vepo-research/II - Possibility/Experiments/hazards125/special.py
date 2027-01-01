from signed import *
class Merged(Gates):
    def events(self):
        self.event={}
        for j in bits(self.H):
            def pair(u,v):
                if u==0 or v==1:return 0
                if u==v and not self.support[u]&j:return 0
                if u==1 and v==0:return 1
                if u>1 and self.nodes[u][0]==j:return pair(self.nodes[u][2],v)
                if v>1 and self.nodes[v][0]==j:return pair(u,self.nodes[v][1])
                k=('p',j if u==v else 0,u,v)
                if k in self.mem:return self.mem[k]
                self.w.add('logic',1,600000)
                b=min((self.nodes[t][0] for t in (u,v) if t>=2),key=self.rank.get)
                l,h=self.nodes[u][1:] if u>1 and self.nodes[u][0]==b else (u,u)
                p,q=self.nodes[v][1:] if v>1 and self.nodes[v][0]==b else (v,v)
                ans=self.make(b,pair(l,p),pair(h,q))
                self.mem[k]=ans
                return ans
            self.event[j]=pair(self.u,self.u)
def test(cls):
    for f,L,lo,x in tiny():
        d=cls(f,L,x,Limited())
        solve(f,L,lo,x,d,mass,oracle(f,L,x))
    w=Limited()
    f,L,lo,x=data('021')
    try:
        d=cls(f,L,x,w)
        print('support',d.support[d.u].bit_count(),list(labels(d.support[d.u]&(x^lo))),w,flush=True)
        d.events()
        print('events',[(j.bit_length(),d.support[u].bit_count()) for j,u in d.event.items()],w,flush=True)
        print('words',Counter(map(len,d.words())),w,flush=True)
        print('021',solve(f,L,lo,x,d),w)
    except OverflowError as ex:print('021',ex,w)
if __name__=='__main__':test(Merged)
