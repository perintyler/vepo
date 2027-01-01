"""Optimal two-message batch communication for independent stagger.Side pairs."""
from math import prod


class Dialogue:
    def __init__(self,diameters):
        self.ds = tuple(diameters)
        if any(type(d) is not int or d<0 for d in self.ds):
            raise ValueError("nonnegative integer diameters required")
        self.leaves = prod(d+1 for d in self.ds if d>=2)
        self.depth = (self.leaves-1).bit_length()
        # Paired blocks and singletons. Index -1 in each row is a zero sentinel.
        self.options = tuple(((d+1)//2,int(d%2==0)) if d>=2 else (0,1)
                             for d in self.ds)
        n = len(self.ds)
        self.count = [[0]*(n+2) for _ in range(n+1)]
        self.count[n][0] = 1
        for i in reversed(range(n)):
            p,s = self.options[i]
            for k in range(n-i+1):
                self.count[i][k] = p*self.count[i+1][k-1]+s*self.count[i+1][k]

    def base(self,k):
        return sum(c << j for j,c in enumerate(self.count[0]) if j>k) >> k

    def encode(self,signals):
        labels = tuple(signals)
        k = sum(x<p for x,(p,s) in zip(labels,self.options,strict=True))
        rank = self.base(k)
        length = self.depth-k
        for i,(x,(p,s)) in enumerate(zip(labels,self.options)):
            if type(x) is not int or not 0<=x<p+s:
                raise ValueError("invalid left signal")
            rank += x*self.count[i+1][k-1]
            k -= x<p
        return format(rank,'0'+str(length)+'b') if length else ''

    def decode(self,bits):
        k = self.depth-len(bits)
        if not 0<=k<=len(self.ds) or set(bits)-set('01'):
            raise ValueError("bad prefix")
        rank = int(bits or '0',2)-self.base(k)
        if not 0<=rank<self.count[0][k]:
            raise ValueError("unknown prefix")
        labels = []
        for i,(p,s) in enumerate(self.options):
            width = self.count[i+1][k-1]
            if rank<p*width:
                x,rank = divmod(rank,width)
                k -= 1
            else:
                rank -= p*width
                x = p
            labels.append(x)
        return tuple(labels)

    def respond(self,prefix,right):
        """Return bits, right-hand local answers."""
        bits,answers = [],[]
        for label,r,(p,s) in zip(self.decode(prefix),right,self.options,strict=True):
            if r.left:
                raise ValueError("expected right choice")
            if label<p:
                bits.append(str(int(label<r.signal)))
            answers.append(r.select(label))
        return ''.join(bits),tuple(answers)

    def complete(self,left,bits):
        result = []
        pos = 0
        for l,(p,s) in zip(left,self.options,strict=True):
            if not l.left:
                raise ValueError("expected left choice")
            if l.signal<p:
                bit = bits[pos:pos+1]
                if bit not in ('0','1'):
                    raise ValueError("invalid reply")
                result.append(l.paid if bit=='1' else l.free)
                pos += 1
            else:
                result.append(l.free)
        if pos!=len(bits):
            raise ValueError("extra bits")
        return tuple(result)
