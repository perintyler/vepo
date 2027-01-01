from real import *
from split import Split
from synthesis import _group
for name,a,b,t in triples():
    f=compile_family(a,b)
    used={abs(x) for c in f.clauses for x in c}
    s=Split()
    before=Counter()
    after=Counter()
    raw=Counter()
    final=Counter()
    try:
        for p,q in _group(f,t).items():
            before[sum(bit.bit_length() in used for bit,_ in q)]+=1
            raw[sum(bool(bit) for bit,_ in q)]+=1
            for sub,z in s.split(q,lines(t.get(p,b''))):
                after[sum(bit.bit_length() in used for bit,_ in sub)]+=1
                final[sum(bool(bit) for bit,_ in sub)]+=1
    except OverflowError as e:
        print(name,'cap',e,flush=True)
        continue
    print(name,len(f.gains),len(used),s.work,flush=True)
    for counts in [raw,final,before,after]:
        print('adjacent',sum(max(0,k-1)*v for k,v in counts.items()),'max',max(counts),sorted(counts.items()),flush=True)
