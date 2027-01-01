from structure788 import *
for n in ['double','greedy']:
    _,rows,vis,s,c,w=inspect(n)
    gate=s[1416]
    i,j=s[1459],s[1464]
    a={abs(t) for row in rows if i in row or j in row or -i in row or -j in row for t in row}-vis
    adj={abs(t) for q in rows if a & set(map(abs,q)) for t in q}-a-{abs(i),abs(j)}
    print(n,sorted(a),sorted(adj),sorted(adj-vis))
    print('outside',sorted((k,v) for k,v in s.items() if abs(v) in adj))
    for r in sorted(adj-vis):print('hidden',r,sorted([sorted(q) for q in rows if r in q or -r in q])[:15])
