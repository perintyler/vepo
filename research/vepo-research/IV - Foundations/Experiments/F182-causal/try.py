from scan import graph
used=8442
for m in (4,5,6):
    for off in ((0,1,3),(0,2,3)):
        S,E=graph(m,off)
        charge=sum(3*len(a) for a in E)
        used+=charge
        p=[0]*len(S)
        steps=40 if m<6 else 30
        for step in range(steps):
            used+=charge
            assert used<350000
            edges=[min((max(p[j]+c for j,c in row),k) for k,row in actions) for actions in E]
            q=[max(0,v) for v,k in edges]
            if p==q:
                print('fixed',m,off,step,p[0],max(p))
                seen={0}
                states=[0]
                for i in states:
                    k=edges[i][1]
                    print(S[i],p[i],k)
                    for j,c in dict(E[i])[k]:
                        if j not in seen:seen.add(j);states.append(j)
                break
            p=q
        else:print('unstable',m,off,p[0],min(p),max(p))
print('units',used)
