"""Choose a policy by asking about paths, using real Git decisions on fresh repositories."""
import json,itertools,subprocess,sys,os,tempfile
from pathlib import Path
from graph import lab, BIN, ROOT, sha

base=(ROOT/'base.ignore').read_text()
assert base.startswith('/target\n')
always={'target/output.o':True,'src/core.rs':False,'README.md':False,'trace.pyc':True}
questions=['cli/target/unit.o','dist/bundle.js','notes/draft.log','workers/build/target/out','dist/index.html','tmp/message.log']
held=['examples/golden.log','cli/target/README','dist/a/b.js','docs/logbook.md']
labels=['target folders inside packages','the root distribution folder','log files']
def ignore(t,d,g):
    return (
        (base.replace('/target\n','target/\n') if t else base) +
        ('/dist/\n' if d else '') + ('*.log\n' if g else ''))
def git_observe(l,content,paths):
    with tempfile.TemporaryDirectory(dir=l.home) as d:
        root=Path(d)
        l.call('git','init','-q',cwd=root)
        (root/'.gitignore').write_text(content)
        for p in paths:
            (root/p).parent.mkdir(exist_ok=True,parents=True)
            (root/p).write_text('fixture')
        seen=set(l.call('git','check-ignore','--no-index','--stdin',stdin='\n'.join(paths)+'\n',cwd=root).splitlines())
        visible=set(l.call('git','ls-files','--others','--exclude-standard',cwd=root).splitlines())
        assert all((p in seen)!=(p in visible) for p in paths)
        return {p:p in seen for p in paths}

def split(rows,options,pool):
    # Weight each observed outcome vector once even if many refs share it.
    classes={tuple(rows[k]['results'][p] for p in pool) for k in options}
    if len(classes)==1:
        return {'refs':options,'classes':1}
    def score(i):
        yes=sum(x[i] for x in classes)
        return (max(yes,len(classes)-yes),len(pool[i]),pool[i])
    i=min(range(len(pool)),key=score)
    return {'refs':options,'classes':len(classes),'ask':pool[i],
            **{str(int(b)):split(rows,[r for r in options if rows[r]['results'][pool[i]]==b],pool) for b in (False,True)}}

def study():
    all_paths=list(always)+questions+held
    rows={}
    with lab({'.gitignore':base}) as l:
        source={'p'+''.join(map(str,x)):ignore(*x) for x in itertools.product([0,1],repeat=3)}
        source['copy']=source['p111']+'# same rules, different author\n'
        source['except']=source['p111']+'!examples/golden.log\n'
        for ref,body in source.items():
            if body==base:
                l.v('new',ref)
            else:
                l.delta(ref,'.gitignore',body)
            assert l.snapshot(ref,{'.gitignore':body})
            obs=git_observe(l,body,all_paths)
            assert all(obs[p]==b for p,b in always.items())
            assert obs==git_observe(l,body,all_paths)
            rows[ref]=dict(hash=sha(body.encode()),rules=[s for s in body.splitlines() if s not in base.splitlines() or 'target' in s],results=obs)
        decision=split(rows,list(rows),questions)
        for k,r in rows.items():
            tree=decision
            path=[]
            while 'ask' in tree:
                q=tree['ask']
                path.append(q)
                tree=tree[str(int(r['results'][q]))]
            assert k in tree['refs'] and len(path)==3
            assert all(all(r['results'][q]==rows[v]['results'][q] for q in questions) for v in tree['refs'])
        assert decision['classes']==8
        assert rows['p111']['results']==rows['copy']['results']
        assert rows['p111']['results'][held[0]]!=rows['except']['results'][held[0]]
        assert split(rows,list(rows),questions+held)['classes']==9
        return dict(controls=always,paths=questions,held=held,labels=labels,rows=rows,decision=decision,**l.evidence())
if __name__=='__main__':
    evidence=study()
    (ROOT/'choices.json').write_text(json.dumps(evidence,indent=2))
    print(len(evidence['rows']),'refs',evidence['decision']['classes'],'visible classes')
