from pathlib import Path
import sys,json,runpy,copy,resource,platform
r=Path(__file__).resolve().parent
from validator import small,wide
def grade(folder):
    sys.path.insert(0,str(folder))
    tests=[list(suite.cases()) for suite in (small,wide)]
    results={}
    for p in sorted(folder.glob('?.py')):
        letter=p.stem
        outcomes=[]
        try:
            f=runpy.run_path(str(p))['solve']
            for group in tests:
                for j,(args,expected) in enumerate(group):
                    cloned=copy.deepcopy(args)
                    actual=f(*cloned)
                    if actual!=expected[letter] or cloned!=args:
                        outcomes.append(dict(index=j,got=repr(actual)[:100],expected=repr(expected[letter])[:100]))
                        break
                else:outcomes.append(len(group))
        except Exception as e:
            outcomes.append(str(e)[:200])
        results[letter]=outcomes
    return results
if __name__=='__main__':
    print(json.dumps(grade(r/sys.argv[1])))
    ru=resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps(dict(platform=platform.system(),user_seconds=ru.ru_utime,system_seconds=ru.ru_stime,maxrss=ru.ru_maxrss)),file=sys.stderr)
