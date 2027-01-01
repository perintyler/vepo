from input import *
price=h.codec(0).index.size
print(TIP,len(jobs),len(h.files),len(F),price,sum(j+1 for j in h.owner))
values=[]
for i in F:
    bit=h.groups[i]&-h.groups[i]
    z=h.codec(bit).index.size
    if z<=8192:values.append((i,h.groups[i].bit_count(),z-price))
print(len(values),values)
