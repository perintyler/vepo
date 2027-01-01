def graph(m,off):
    def go(s,j,b):
        x=s[:j]+b+s[j+1:]
        i=0
        while True:
            row=''.join(x[k] for k in off)
            if '.' in row and all(a==b or a=='.' for a,b in zip(row,'ABC')):return x,4-3*i
            x=x[1:]+'.'
            i+=1
    states=['.'*m]
    ids={states[0]:0}
    arcs=[]
    for s in states:
        actions=[]
        for j in range(m):
            if s[j]!='.':continue
            branches=[]
            for a in 'ABC':
                t,c=go(s,j,a)
                if t not in ids:
                    ids[t]=len(states)
                    states.append(t)
                branches.append((ids[t],c))
            actions.append((j,branches))
        arcs.append(actions)
    return states,arcs
for m in (4,5,6):
    for off in ((0,1,3),(0,2,3)):
        S,E=graph(m,off)
        print(m,off,len(S),sum(3*len(a) for a in E))
