"""Simultaneous route choices for integer min-plus factorizations of width two."""
from dataclasses import dataclass

from menus import transpose


@dataclass(frozen=True)
class Choice:
    signal: int
    free: int
    paid: int
    left: bool

    def select(self,received):
        if self.free==self.paid:
            return self.free
        pay = self.signal<received if self.left else self.signal<=received
        return self.paid if pay else self.free


@dataclass(frozen=True)
class Side:
    offset: tuple
    weight: tuple
    left: bool

    def size(self):
        d = max(self.weight)
        return 1 if d<=1 else 1+(d+int(not self.left))//2

    def offer(self,prices):
        if len(prices)!=len(self.offset) or any(type(x) is not int for x in prices):
            raise ValueError("one integer price per local route required")
        a = [x+u for x,u in zip(prices,self.offset)]
        b = [x+u for x,u in zip(a,self.weight)]
        free = min(range(len(a)),key=lambda i:(a[i],b[i]))
        paid = min(range(len(b)),key=b.__getitem__)
        if max(self.weight)<=1:
            return Choice(0,free,free,self.left)
        delta = b[paid]-a[free]
        return Choice((delta+int(not self.left))//2,free,paid,self.left)


def factor(matrix):
    """Recover C_ij = r_i+s_j+min(x_i,y_j) with identical weight extrema."""
    columns = transpose(matrix)
    for row in matrix:
        for j,col in enumerate(columns):
            offsets = tuple(v-row[j] for v in col)
            core = tuple(tuple(v-u-w for v,w in zip(line,row))
                         for line,u in zip(matrix,offsets))
            x = tuple(map(max,core))
            y = tuple(map(max,zip(*core)))
            if all(v==min(x[i],y[k]) for i,line in enumerate(core)
                   for k,v in enumerate(line)):
                return Side(offsets,x,True),Side(tuple(row),y,False)
    raise ValueError("requires more than two min-plus terms")
