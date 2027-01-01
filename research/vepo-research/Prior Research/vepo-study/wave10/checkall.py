from pins import *
import concurrent.futures as cf,resource
def check(k):
    target=base/k if k in ('base','final')else base/'submissions'/k
    out=sp.check_output([sys.executable,'-B',base/'held/check.py',target])
    data=[json.loads(line)for line in out.splitlines()]
    save('held-'+k,data)
    print(k,len(data),[(r['case'],r['status'],r.get('error','')[:120]) for r in data if r['status']!='pass'])
if __name__=='__main__':
    with cf.ThreadPoolExecutor(2)as pool:list(pool.map(check,sys.argv[1:]))
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    save('cost-'+sys.argv[1],dict(cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss))
