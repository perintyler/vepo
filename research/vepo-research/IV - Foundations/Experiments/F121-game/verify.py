from math import exp,log
used=0
def charge(n):
    global used
    assert used+n<=150000
    used+=n
def majorant(line):
    stack=[]
    charge(4*len(line))
    for j,y in enumerate(line):
        while len(stack)>=2:
            a,b=stack[-2:]
            if (line[b]-line[a])*(j-b)>(y-line[b])*(b-a):
                break
            stack.pop()
        stack.append(j)
    out=[0.]*len(line)
    for a,b in zip(stack,stack[1:]):
        for i in range(a,b+1):
            out[i]=((b-i)*line[a]+(i-a)*line[b])/(b-a)
    assert all(a>=b-1e-10 for a,b in zip(out,line))
    return out

def game(n,N,actions):
    S=[j/N for j in range(N+1)]
    H=[(c,[-log(sum(p*exp(-s*i)/9 for i,p in enumerate(w))) for s in S]) for c,w in actions]
    budget=7*n//2
    prev=[[0.]*(N+1) for i in range(budget+1)]
    rates=[]
    for r in range(1,n+1):
        curr=[]
        for b in range(budget+1):
            if b>4*r:
                curr.append(curr[-1])
                continue
            charge((N+1)*len(H))
            line=[max(h[j]+prev[b-c][j] for c,h in H if c<=b) for j in range(N+1)]
            curr.append(majorant(line))
        prev=curr
        if r%2==0:
            v=31/40
            ans=max((x/r-v*s,s) for x,s in zip(curr[7*r//2],S))
            rates.append(ans)
    return rates
for n,N in [(4,32),(8,64)]:
    r=game(n,N,[(0,[9]),(2,[3,6]),(3,[5,0,4]),(4,[1,8])])
    print(n,N,r)
    assert r[-1][0]>.0123
print('charged',used)
