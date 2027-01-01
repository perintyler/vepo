from progress import _bits
from input import *
from events import _match
early=(1<<largest)-1
left=list(_bits(early&~anchors));right=list(_bits(anchors&~early))
print(n,largest,len(left),weights[:4],weights[32],weights[132],sum(weights[:133])*3+sum(weights[:33]))
print(Counter(weights[i] for i in _bits(anchors)).most_common(10))
print(sorted((anchors&~rows[i]).bit_count() for i in range(n) if not anchors>>i&1)[:20])
m=_match(left,right,lambda i,j:not rows[i]>>j&1)
print('match',len(m),'missing',set(left)-{i for i,j in m})
print('limits',sorted((len(right)-sum(rows[i]>>j&1 for j in right),i,weights[i]) for i in left)[:10])
