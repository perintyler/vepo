import random,sys,subprocess,string,hashlib,json,re
from pathlib import Path
rng=random.Random(8201)
def make(form,words):
    a=form.split('@')
    assert len(a)==len(words)+1
    s=a[0]
    spans=[]
    for w,b in zip(words,a[1:]):
        spans.append((len(s),len(s)+len(w)))
        s+=w+b
    return s.encode(),spans
def key(row):
    s,r=row
    if not (1<=len(s)<=1024 and s.isascii() and b'\0' not in s and r):return
    k=[]
    p=0
    for i,j in r:
        if not (p<=i<j<len(s) and re.fullmatch(rb'[a-zA-Z][a-zA-Z0-9_]{1,62}',s[i:j])):return
        if (i and re.match(rb'\w',s[i-1:i])) or re.match(rb'\w',s[j:j+1]):return
        k.append(s[p:i+1])
        p=j
    return (*k,s[p:])
def framed(row,m):
    s,r=row
    mask=bytearray(b'0'*len(s))
    for i,j in r:mask[i:j]=b'1'*(j-i)
    return str(len(s)).encode()+b'\n'+s+(bytes(mask) if m else b'')
def collect(path,rows,m):
    lines=[]
    for i in range(0,len(rows),180):
        buf=b''.join(framed(x,m) for x in rows[i:i+180])
        lines.extend(subprocess.check_output([path],input=buf).decode().splitlines())
    assert len(lines)==len(rows)
    return lines
forms=['var @ int\n','func @(Xx int) int { return @ + Xx }\n','type @ struct { @ int }\n','var @ = @\nvar @ = 1\n','func main(){ @,@ := 1,2; println(@,@) }\n','const @ = 7 // check\n','var @ [12]int\n']
rows=[]
groups=[]
for g,f in enumerate(forms):
    count=f.count('@')
    for t in range(65):
        ws=['qq' if t in (0,64) else 'q'+''.join(rng.choices(string.ascii_letters+string.digits+'_',k=(62 if t==1 else rng.randrange(1,63)))) for i in range(count)]
        if t in (2,3) and count==2:ws=['qq','qqqqq'][::1 if t==2 else -1]
        rows.append(make('package p\n'+f,ws))
        groups.append(g)
for t in range(14):
    rows.append(make('package p\nvar @ = %d\n'%t,['qq']))
    groups.append(7)
bad=[('var @ int\n',w) for w in ('q','q'*64,'q'*254,'q'*255,'foo','for','format','q-q','q ')]
bad+=[('var x@ int\n','qq'),('var @x int\n','qq'),('var @ = )\n','qq'),('var x = "@"\n','qq'),('// @\n','qq'),('var x = @','qq')]
bad+=[('type t struct { for var : , {  @  ] y { := ) }\n\n','q'*k) for k in (2,3)]
neg=[make('package p\n'+f,[w]) for f,w in bad]
s,r=rows[0]
assert key((s,r+r)) is None
assert len(rows)+len(neg)<=500
a=rows+neg
print('framed sha',hashlib.sha256(b''.join(framed(x,True) for x in a)).hexdigest())
m=[list(map(int,l.split())) for l in collect(sys.argv[1],a,True)]
ref=[l.split('\t') for l in collect(sys.argv[2],a,False)]
print('paid parses',2*len(a),'generated visits',sum(q[3] for q in m),'log messages',sum(int(q[1]) for q in ref))
for i in range(len(rows),len(a)):
    print(i,repr(a[i][0][:53]),m[i],ref[i][-1])
    assert m[i][0]
for g in range(8):
    indices=[i for i,h in enumerate(groups) if h==g]
    unique={}
    bywidth={}
    guard={}
    for i in indices:
        s,r=rows[i]
        k=key(rows[i])
        assert k
        unique.setdefault(s,i)
        bywidth.setdefault((k,tuple(j-i for i,j in r)),i)
        guard.setdefault(k,i)
        if m[guard[k]][0]==0:
            assert ref[i][-1]=='clean' and m[i][0]==0,(i,ref[i],m[i])
    print(g,'rows',len(indices),'input bytes',sum(len(rows[i][0]) for i in indices),'anchor',m[indices[0]],'guards failed',sum(m[i][0]!=0 for i in indices))
    for name,d in [('exact',unique),('width',bywidth),('variable',guard)]:
        paid=set(d.values())
        if name!='exact':
            for i in unique.values():
                k=key(rows[i])
                if name=='width':k=(k,tuple(j-i for i,j in rows[i][1]))
                if m[d[k]][0]:paid.add(i)
        print(name,len(paid),*(sum(m[i][j] for i in paid) for j in (3,4,5,6)),sum(int(ref[i][1]) for i in paid))

