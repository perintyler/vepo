from spectrum763 import *
def query(key,args,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq=biased(a,8)[0]
    z=Spectrum(seq)
    try:
        t=z.solve(a,seq,yes,no)
        if not yes and not no:
            parent=Path(__file__).parent.parent
            def lines(run):
                return (parent/run/'scope.log').read_text().splitlines()
            prior=next(s for s in lines('delay761') if s.startswith('ok '+str(key)+' 2 '))
            assert stats(t)==ast.literal_eval(prior[prior.rindex('('):])
            ix=Nearest(*args)
            assert (ix.distance,ix.count)==stats(t)[2:]
            for run in ('plan757','radius756'):
                for line in lines(run):
                    prefix='ok '+str(key)+' '
                    if line.startswith(prefix):
                        s=line[len(prefix):]
                        k=int(s.split()[0])
                        expected=ast.literal_eval(s[s.index('('):s.index(')')+1])
                        assert tuple(t.get(min(t)+j,0) for j in range(k+1))==expected
                        z.w['prefix']+=1
        mode=max(t,key=t.get)
        print('ok',key,sorted(yes),sorted(no),min(t),max(t),len(t),mode,dict(z.w),list(t.values()) if len(t)==max(t)+1-min(t) else t)
        return t
    except (OverflowError,RecursionError) as e:
        print('unknown',key,str(e),dict(z.w))
        return 'unknown'
if __name__=='__main__':
    for key,args in cases():
        if key in ['double',((8,0),0),((16,0),5)]:query(key,args)
