from compare795 import *
def selected(x,y):
    shared=x['compiler']
    full=compute(x)
    cut=compute(y)
    return [full['combined'],cut['combined'],cut['terms'],full['updates'],cut['updates']]
def report(tag,group):
    items=[selected(x,y) for x,y in zip(a,b) if not ('unknown' in x or 'unknown' in y) and group(x['name'])]
    print(tag,len(items),[sum(v) for v in zip(*items)])
    marks=sorted(q/p for p,q,*_ in items if p)
    if marks:
        print('range',marks[0],marks[(len(marks)-1)//2],marks[-1])
report('history24',lambda k:type(k)==list)
report('earlier',lambda k:type(k)==list and k[0][1]!=0)
report('heavy',lambda k:type(k)==list and k[0][1]==0)
report('design',lambda k:type(k)==str)
