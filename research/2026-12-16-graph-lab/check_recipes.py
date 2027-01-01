"""Remote audit of the nine exported recipes, restricted to this lab's ten policies and one negative control."""
import json,os,subprocess,tempfile,itertools,sys,re
from pathlib import Path
from choices import ignore
from graph import ROOT
recipes=json.loads((ROOT/'recipes.json').read_text())
source={'p'+''.join(map(str,x)):ignore(*x) for x in itertools.product([0,1],repeat=3)}
source['copy']=source['p111']+'# same rules, different author\n'
source['except']=source['p111']+'!examples/golden.log\n'
source['hide_everything']='*\n'
tests=[]
for name,body in source.items():
    with tempfile.TemporaryDirectory() as d:
        env=dict(PATH=os.environ['PATH'],HOME=d,GIT_CONFIG_NOSYSTEM='1')
        subprocess.run(['git','init','-q'],cwd=d,env=env,check=True)
        (Path(d)/'.gitignore').write_text(body)
        for bits,recipe in recipes.items():
            script=recipe['script']
            for line in script.splitlines():
                assert line in ('#!/bin/sh','[ "$?" -eq 1 ] || exit 1','[ "$?" -eq 0 ] || exit 1') or re.fullmatch(r'git check-ignore --no-index -q -- [a-zA-Z0-9_./-]+',line)
            proc=subprocess.run(['sh'],cwd=d,env=env,input=script,text=True,capture_output=True)
            assert proc.returncode in (0,1) and not proc.stderr,proc
            expected=name in recipe['refs']
            tests.append(dict(recipe=bits,candidate=name,expected=expected,passed=proc.returncode==0))
            assert expected==(proc.returncode==0),tests[-1]
assert len(tests)==99
(ROOT/'recipe-results.json').write_text(json.dumps(tests,indent=2))
print(len(tests),'comparisons with generated checks,',sum(t['passed'] for t in tests),'matches')
