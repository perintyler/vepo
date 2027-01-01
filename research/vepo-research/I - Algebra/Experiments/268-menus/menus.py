"""Exact finite private-price signals for a public integer interaction matrix."""
from tolls import protocol


def transpose(matrix):
    if not matrix or not matrix[0] or any(len(r)!=len(matrix[0]) for r in matrix):
        raise ValueError("nonempty rectangular interaction required")
    if any(type(x) is not int for r in matrix for x in r):
        raise ValueError("integer interactions required")
    return tuple(zip(*matrix))


def normal(v):
    return tuple(x-v[0] for x in v)


def spread(x,y):
    d = tuple(a-b for a,b in zip(x,y,strict=True))
    return max(d)-min(d)


def signal(matrix,prices):
    """Vector of minimum costs facing the other author, up to translation."""
    if len(prices)!=len(matrix) or any(type(x) is not int for x in prices):
        raise ValueError("one private integer price per own route required")
    return normal(tuple(min(x+a for x,a in zip(col,prices)) for col in transpose(matrix)))


def dual(matrix,v):
    return signal(transpose(matrix),tuple(-x for x in v))


def hull(matrix,limit=100000):
    """Traverse the projective lattice points via single-coordinate increases."""
    rev = transpose(matrix)
    queue = [normal(matrix[0])]
    seen = set(queue)
    for v in queue:
        for k in range(len(v)):
            if limit<=0:
                raise OverflowError("candidate step limit")
            limit -= 1
            u = v[:k]+(v[k]+1,)+v[k+1:]
            w = dual(rev,dual(matrix,u))
            if w not in seen:
                queue.append(w)
                seen.add(w)
    return tuple(queue)


def codebook(vectors):
    adj = [sum(1<<j for j,w in enumerate(vectors) if spread(v,w)>=2)
           for v in vectors]
    labels,clique = protocol(adj)
    return dict(zip(vectors,labels)),tuple(vectors[i] for i in clique)


def reply(book,label,prices):
    """Receiver's return message is the chosen receiver index."""
    group = [v for v,c in book.items() if c==label]
    if not group or len(prices)!=len(group[0]) or any(type(x) is not int for x in prices):
        raise ValueError("valid label and integer prices required")
    return min(range(len(prices)),key=lambda j:len(group)*prices[j]+sum(v[j] for v in group))


def recover(matrix,prices,j):
    return min(range(len(matrix)),key=lambda i:prices[i]+matrix[i][j])
