def runs(old,new):
    p=0
    while p<len(new):
        if new[p]==old[p]:
            p+=1
            continue
        i=p
        while p<len(new) and new[p]!=old[p]:p+=1
        yield i,p
def d(i):return len(str(i))
def group(R,ties=True):
    merged=[]
    for i,j in R:
        if merged:
            a,b=merged[-1]
            gain=d(b)+d(i)+2-(i-b)
            if gain>0 or (gain==0 and ties):
                merged[-1]=a,j
                continue
        merged.append((i,j))
    return merged
def payload(R,s):
    return f'{len(R)}\n'.encode()+b''.join(f'{i} {j}\n'.encode()+s[i:j] for i,j in reversed(R))
def choice(a,b,m):
    full=f'{len(b)} 1\n'.encode()+b
    if m=='full' or a is None:return full,1,0,0
    R=list(runs(a,b))
    if m in ['merge','best','strict']:R=group(R,m!='strict')
    body=f'{len(b)} 2\n'.encode()+payload(R,b)
    if m in ['cap','best','strict'] and len(full)<len(body):return full,1,0,0
    data=bytearray(a)
    for i,j in R:data[i:j]=b[i:j]
    assert data==b
    return body,0,len(R),sum(j-i for i,j in R)
