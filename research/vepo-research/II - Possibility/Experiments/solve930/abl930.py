from order929 import *
class Plain(Front):
    remove=Saturation.remove
    exclusions=Saturation.exclusions
class Threshold(Front):
    exclusions=Saturation.exclusions
class Walk(Front):
    remove=Saturation.remove

def run(bits,local,weights,cap,tag,cls):
    w=Budget()
    w.charge('live',128)
    r=dict(tag=tag,work=w,phase='build')
    b=cls.__new__(cls)
    try:
        b.__init__(sorted(bits),local,weights,cap,w,tag)
        r.update(phase='cut',built=b.record(),reach=b.count(b.layers[0]))
        r['cuts']=[]
        for cut in b.exclusions():r['cuts'].append(cut)
        r['phase']='done'
    except OverflowError as e:r['error']=str(e)
    if hasattr(b,'legal'):
        r['legal']=b.count(b.legal)
        if r['phase']=='build':r['phase']='close'
    r.update(b.record())
    return r

def main():
    z,f=src('unix')
    w=Budget()
    a,b,k,g,rules,weights=prepare(z,f,w)
    for bits in components(weights,rules,w):
        if sum(weights[i] for i in bits)<=k:continue
        for side,local in enumerate(contexts(bits,rules,w)):
            answers={}
            cuts=[]
            for cls in [Plain,Threshold,Walk,Front]:
                gc.collect()
                r=run(bits,local,weights,k,'DI',cls)
                r['method']=cls.__name__
                i=min(len(cuts),len(r.get('cuts',[])))
                if i:assert cuts[:i]==r['cuts'][:i]
                if 'cuts' in r and len(r['cuts'])>len(cuts):cuts=r['cuts']
                print(json.dumps(dict(r,side=side,n=len(bits)),sort_keys=True),flush=True)
                for key in ['legal','reach']:
                    if key in r:assert answers.setdefault(key,r[key])==r[key]
if __name__=='__main__':main()
