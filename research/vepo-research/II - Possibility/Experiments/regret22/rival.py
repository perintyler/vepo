from real import *
n,r,e,seq=data()
primary=Preferences(n,r,seq)
total=primary.base_calls
for rule in list(e)+[(-46,7),(-54,46),(-58,7),None]:
    try:
        c=Preferences(n,r+((rule,) if rule else e),seq)
        total+=c.base_calls
        print(rule,c.base_nodes,c.base_calls)
    except OverflowError as ex:
        total+=2000000
        print(rule,ex)
    if total+2000000>20000000: break
print('construction only',total)
