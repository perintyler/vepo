from pathlib import Path
s=Path('compact.py').read_text()
s=s.replace('from back import *','from back import *\nimport heapq')
s=s.replace('            q=deque()', '''            q=[]
            masses={0:0,1:1<<self.n}
            def mass(u):
                if u not in masses:
                    _,a,b=self.node[u]
                    masses[u]=(mass(a)+mass(b))//2
                return masses[u]''').replace('u=(urgent or q).popleft()', 'u=urgent.popleft() if urgent else heapq.heappop(q)[1]').replace('(urgent if val==1 else q).append(v)','if val==1:urgent.append(v)\n                        else:heapq.heappush(q,(-mass(val),v))')
s=s.replace('    m=[r[1] for r in rows]', '''    weights=Counter(abs(t)-1 for edges in graph for v,t in edges if t)
    order=sorted(range(n),key=lambda i:(-weights[i],i))
    pos={i:j for j,i in enumerate(order)}
    def lit(t):return (1+pos[abs(t)-1])*(1 if t>0 else -1) if t else 0
    graph=[[(v,lit(t)) for v,t in edges] for edges in graph]
    def perm(m):return sum(1<<pos[b.bit_length()-1] for b in bits(m))
    rows=[[name,perm(m),perm(lo),perm(hi)] for name,m,lo,hi in rows]
    m=[r[1] for r in rows]''')
s=s.replace('[n,d.node,matrix,powers,best]', '[n,d.node,matrix,powers,best,order]')
Path('order.py').write_text(s)
