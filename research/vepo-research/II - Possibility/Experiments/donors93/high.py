from probe import *
def sub(mask0):
    m=mask0
    while True:
        yield m
        if not m:break
        m=(m-1)&mask0
def check(z,i,y,A,B):
    S=A&B
    e=B&~A
    highA=mask(y,1384,full&~S)
    lowB=mask(y,i,full&~S,True)
    highB=mask(y,i,full&~S)
    print('common',S.bit_count(),'A extra',list(x.bit_length() for x in bits(highA&~S)),'B dropped',list(x.bit_length() for x in bits(B&~lowB)),'B added',list(x.bit_length() for x in bits(highB&~B)))
    assert (highA&~S).bit_count()<=11
    choices={(a_,a_&x) for t in sub(highA&~S) for x in [(y&S)|t] for a_ in [d.value(x,a)]}
    conf=set()
    for t in sub(e):
        x=(y&~e)|t
        b=mask(x,i)
        if not S&~b:conf.add((b,b&x))
    print('A traces',len(choices),'B confined',len(conf))
if __name__=='__main__':
    for tup in json.loads((Path(sys.argv[1])/'witness.json').read_bytes()):
        if tup[0]=='removed_log' and tup[-1].bit_count()>tup[-2].bit_count():check(*tup)
    print(w)
