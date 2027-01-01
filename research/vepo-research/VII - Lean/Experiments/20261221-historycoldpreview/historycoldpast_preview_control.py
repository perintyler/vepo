"""Check encoded histories, duplicate keys and errors."""
from itertools import product
from historycoldpast_sufficient_control import safe
from historycoldguard_law_control import feasible


def view(t,i,d):
    return t[:i],t[i:i+d]


def path(t,d):
    return tuple(view(t,i,d) for i in range(len(t)+1)),t


def trial(a,b):
    count=0
    for d in range(3):
        for es in product(product([a,b,None],[False,True]),repeat=2):
            old=[path(es,d)]
            add=[path(((x,False),),d) for x in (a,b,None)]
            assert safe(old,add)
            assert feasible(old,1)==feasible(old+add,1)
            count+=1
    return count


def run(where,build=False):
    print(trial(0,1)+trial(0,0),"preview checks including aliases")
