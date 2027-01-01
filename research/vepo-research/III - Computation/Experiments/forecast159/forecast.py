class Forecast:
    """Each prefix gets at most one forecast, never a list of all completions."""
    def __init__(self,n):
        self.n=n
        self.A=[[0]*(n+1)]
        self.d=0
        while self.d<n:
            d=self.d+1
            col=[d]
            for i in range(1,n+1):
                col.append(self.A[-1][i-1]+max(0,col[-1]-1))
            if col[-1]:break
            self.A.append(col)
            self.d=d
    def __call__(self,bits):
        a=list(bits)+[1]
        m=self.n-len(a)
        d=self.d-a.count(0)
        if d<=0 or not self.A[d][m]:return None
        rank=0
        while m:
            left=self.A[d-1][m-1]
            if rank<left:
                d-=1
                a.append(0)
            else:
                rank=rank-left+1
                a.append(1)
            m-=1
            assert rank<self.A[d][m]
        return tuple(a)

