from collections import Counter
class Router:
    """Colors are nonnegative integers, -1 means empty."""
    def __init__(self,word,initial):
        self.k=k=len(initial)
        self.word=word
        self.at=0
        self.busy=False
        self.cost=Counter(initial=k,reverse=len(word))
        self.stacks={}
        self.big=[None]*(len(word)+1)
        for i in reversed(range(len(word))):
            x=word[i]
            assert x>=0
            r=min(k,1+self.need(x,i+1))
            self.stacks.setdefault(x,[]).append((i,r))
            if 2*r>k:self.big[i]=x
            else:
                y=self.big[i+1]
                if y is not None and 2*self.need(y,i)>k:self.big[i]=y
        self.bags={}
        self.keys=[]
        self.index={}
        self.many=None
        for j,y in enumerate(initial):
            assert y>=-1
            self.add(j,y)
    def need(self,y,t):
        self.cost['queries']+=1
        st=self.stacks.get(y)
        if not st:return 0
        pos,r=st[-1]
        assert pos>=t
        return max(0,r-(pos-t))
    def add(self,j,y):
        if y not in self.bags:
            self.index[y]=len(self.keys)
            self.keys.append(y)
            self.bags[y]=[]
        self.bags[y].append(j)
        if 2*len(self.bags[y])>self.k:self.many=y
    def start(self):
        assert not self.busy
        self.busy=True
        t=self.at
        x=self.word[t]
        pos,r=self.stacks[x].pop()
        assert pos==t
        self.at+=1
        self.cost['forward']+=1
        self.selected=None
        if len(self.bags.get(x,()))==self.k:return None
        for y in (self.many,self.big[t+1]):
            self.cost['checks']+=1
            if y in (x,None,-1):continue
            if len(self.bags.get(y,()))+self.need(y,t+1)>self.k:break
        else:y=self.keys[int(self.keys[0]==x)]
        bag=self.bags[y]
        j=bag.pop()
        if self.many==y and 2*len(bag)<=self.k:self.many=None
        if not bag:
            pos=self.index.pop(y)
            last=self.keys.pop()
            if pos<len(self.keys):
                self.keys[pos]=last
                self.index[last]=pos
            del self.bags[y]
        self.selected=j
        return j
    def finish(self,success):
        assert self.busy
        self.busy=False
        if self.selected is not None:
            if not success:self.cost['resets']+=1
            self.add(self.selected,self.word[self.at-1] if success else -1)

