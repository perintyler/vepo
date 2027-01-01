"""Independent test for necessity and sufficiency of the union criterion."""
from collections import defaultdict
from historypreview_compare_control import language,game,product,fits
from historypreview_need_control import need


def unions(ts,d):
    data=defaultdict(set)
    for t in ts:
        for i in range(len(t)+1):
            data[t[:i],t[i:i+d]].update(need(t[i:]))
    return data


def run(where,build=False):
    ts=sorted(language((1,0,(0,0)),(0,1),3,False))
    langs=[ts[::2],ts[1::2],ts[:8],ts[-8:],ts,[]]
    for a in range(1,8):
        langs.append([t for i,t in enumerate(ts) if (i*a)%11<5])
    count=0
    for l,d in product(langs,range(5)):
        data=unions(l,d)
        for cap in [(1,0,(0,0)),(2,1,(1,1)),(2,1,(0,1)),(0,0,(0,0))]:
            assert game(l,d,cap)==all(fits(cap,s) for s in data.values())
            count+=1
    print(count,"games on restricted and empty languages")
