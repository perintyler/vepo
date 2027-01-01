"""Apply the actual four maintenance changes in one pinned batch."""
from submit import *
import difflib,os,uuid,ast
sys.path.insert(0,str(base/'final'))
import context_edit as ce
from wire import encode
os.environ['VEPO_BIN']=str(root/'union')
control='66eb47924d28bc040963091a3e0fc7fe2c41c7bde5c25d818c6508739d22ec0a'
targets={'scripts/'+f+'.py':roots for f,roots in dict(bench_guard=['judge'],proc_sampler=['TreeTracker'],queue_report=['load'],replay_trace=['parse_trace_file_with_stats']).items()}
def data(p,after=False):
    return (root/'wave5'/('final'if after else 'base')/Path(p).name).read_bytes().decode()
def patches(p):
    a,b=data(p),data(p,True)
    x,y=a.splitlines(True),b.splitlines(True)
    edits=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        if op=='equal':continue
        if i==j or a.count(''.join(x[i:j]))!=1:
            if i and x[i-1].strip() and a.count(x[i-1])==1:
                i-=1;k-=1
            else:
                while j<len(x) and (i==j or a.count(''.join(x[i:j]))!=1):j+=1;l+=1
        edits.append([p,''.join(x[i:j]),''.join(y[k:l])])
    return edits
def measure():
    result={}
    for p,roots in targets.items():
        s=data(p)
        def size(h):
            parts=ce.excerpts(s,roots,h)
            assert all(s[a:b]==piece for a,b,piece in parts)
            return len(encode(parts))
        rule=ce.excerpts(s,roots,None)
        for _,old,_ in patches(p):
            assert any(old in piece for _,_,piece in rule),(p,old[:80])
        result[p]=dict(full=len(encode([[0,len(s),s]])),fixed48=size(48),separate=size(0),
                       compact=size(None),windows=len(rule),shown=sum(len(t.encode()) for _,_,t in rule),raw=len(s.encode()))
    return result
if __name__=='__main__':print(measure())

def requests():
    edits=[row for p in targets for row in patches(p)]
    for row in edits[::2]:row[0]=Path(row[0]).name
    return edits

def require_error(fn,exc=ValueError):
    try:fn()
    except exc:return
    raise AssertionError('unexpected success')

def live():
    tag=prefix+'exercise-'+uuid.uuid4().hex[:10]
    cli('fork',control,tag)
    bundle=ce.packet(control,targets)
    edits=requests()
    assert head(tag)==control
    for p in targets:assert ce.read(control,p)==data(p)
    assert len(ce.prepare(bundle,edits))==4
    for bad in (['bad.py','missing','ok'],edits[0],['bench_guard.py','def judge(', 'def bad bad(']):
        require_error(lambda:ce.apply(tag,bundle,edits+[bad]))
        assert head(tag)==control
    p='scripts/bench_guard.py'
    spans=bundle['windows'][p]
    hidden=data(p)[spans[0][1]-5:spans[1][0]+5]
    assert hidden in data(p)
    require_error(lambda:ce.apply(tag,bundle,[[p,hidden,'']]))
    assert head(tag)==control
    # Exercise CLI-level rollback: a failed second guard must leave no first write.
    bad=ce.prepare(bundle,edits)
    bad[-1]['expected_digest']='<missing>'
    check=sp.run([root/'union','edit',tag,'--batch','-','--expected-delta-id',control],
                 input=encode(bad),capture_output=True)
    assert check.returncode and head(tag)==control
    result=ce.apply(tag,bundle,edits)
    pin=head(tag)
    assert pin!=control
    modes={}
    for p in targets:
        assert ce.read(pin,p)==data(p,True)==ce.read(parent,p)
        v=json.loads(cli('read',pin,p,'--json'))
        assert v['executable']==(p=='scripts/replay_trace.py')
        modes[p]=v['executable']
    require_error(lambda:ce.apply(tag,bundle,edits),sp.CalledProcessError)
    assert head(tag)==pin
    require_error(lambda:ce.suggest(bundle,pin))
    # An independent revision inserts text before every visible window in one file.
    moved=tag+'-moved'
    cli('fork',control,moved)
    extra='# independent note\n'
    cli('edit',moved,p,'--expected-delta-id',control,'--stdin',data=(extra+data(p)).encode())
    new=head(moved)
    suggestion=ce.suggest(bundle,new)
    assert all((a+len(extra),b+len(extra))==xy for (a,b,_),xy in zip(bundle['windows'][p],suggestion['suggested_ranges'][p],strict=True))
    assert head(moved)==new
    log=json.loads(cli('op','log','--ref',tag,'-l','3','--json'))
    assert len(log)==2 and log[0]['old_delta_id']==control and log[0]['new_delta_id']==pin
    return dict(measures=measure(),revision=pin,root=control,edits=len(edits),modes=modes,
                suggestion=suggestion,op=log,atomic_failure=check.stderr.decode()[:350],message=result.decode())
