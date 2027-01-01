from summaries import plan
steps=0
cases=[]
for q in range(2,13):
    for h in range(1,15):
        n=q*h
        assert steps+2*n*n<1200000
        p=plan(n,q,"rotate")
        steps+=p.memberships
        cases.append((p.peak-h,p.memberships-q*h*(h+1)//2,q,h))
for i in (0,1):
    print('worse',sum(t[i]>0 for t in cases),'ties',sum(t[i]==0 for t in cases),'best',min(cases,key=lambda x:x[i]),'worst',max(cases,key=lambda x:x[i]))
print('memberships',steps)
