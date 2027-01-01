from integrate import *
import runpy
def probe():
    out={}
    for team in teams:
        def load(c):
            return runpy.run_path(str(base/'submissions'/who(team,c)/(c+'.py')))
        focus=load('A')['focus']
        translate=load('D')['translate']
        def result(arg):
            try:return list(map(list, translate('ab','ab',arg)))
            except Exception as e:return type(e).__name__
        out[team]=dict(nested=list(map(list,focus('x=0\ndef f():\n    x += 1\n',['f']))),
            malformed=result([None]),valid=result([[0,2]]))
    return out
if __name__=='__main__':
    x=probe();save('counterexamples',x);print(x)
