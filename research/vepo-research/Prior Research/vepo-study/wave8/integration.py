from analysis import *
def run():
    data=load('results')
    core={p.name:p.read_bytes() for p in (common/'base').glob('*.py')}
    work=[]
    for tag,row in data['portfolios'].items():
        suites={s:suite_names()[s]for s in row['valid']}
        source={**core,**{p[0]+'.py':(base/'review'/(s+'.py')).read_bytes() for s,p in suites.items()}}
        for s in suites:
            k,c=load('key')[s]
            assert sha(source[suites[s][0]+'.py'])==load('receipts')[tag]['files'][path(k,c)]['sha']
        work.append((tag,'control',source,suites))
        for n,title,p,code,t,w in variants():
            if n in data['viable']:work.append((tag,n,{**source,p:code},suites))
    def execute(job):
        tag,n,src,groups=job
        report=attempt(src,groups)
        for s,row in report['groups'].items():assert good(row)==(n not in data['coverage'][s]),(tag,n,s,row)
        return tag,n,report
    out=defaultdict(dict)
    with cf.ThreadPoolExecutor(3)as pool:
        for tag,n,result in pool.map(execute,work):out[tag][n]=result
    return out
if __name__=='__main__':
    r=run();save(base/'integration.json',r);print(len(r),sum(map(len,r.values())))
