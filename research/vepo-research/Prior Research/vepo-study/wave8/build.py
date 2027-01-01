from pathlib import Path
import json,hashlib,sys,subprocess as sp,os
base=Path(__file__).resolve().parent
root=base.parent
common=base
replicate=os.environ.get('STUDY_REPLICATE')=='1'
if replicate:base=common/'replicate'
seed=(root/'ledger.id').read_text().strip()
os.environ['VEPO_BIN']=str(root/'union')
sys.path.insert(0,str(root/'wave6/final'))
import context_edit as editor
sys.path.insert(0,str(root/'wave7/final'))
from rounds import step
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,indent=1))
def sha(data):return hashlib.sha256(data).hexdigest()
def cli(*args,data=None):return sp.check_output([root/'union',*args],input=data)
def head(tag):
    rows=json.loads(cli('op','log','--ref',tag,'-l','1','--json'))
    return rows[0]['new_delta_id']if rows else None
mods=dict(P='proc_sampler',Q='queue_report',B='bench_guard',R='replay_trace')
roots=dict(P=['Proc','TreeTracker'],Q=['validate','load'],B=['judge'],R=['parse_trace_file_with_stats'])
tests=dict(P='test_proc_sampler',Q='test_queue_bench',B='test_bench_guard',R='test_replay_trace')
classes=dict(P=['TreeTrackerTests','TrackerTest'],Q=['QueueReportTests'],B=['JudgeTest','BenchGuardTests'],R=['TraceTimingTests'])
def source(c):return 'scripts/'+mods[c]+'.py'
def allocation():
    graphs={}
    for c in mods:
        g=read(root/'wave7'/(c+'.workflow.json'))
        graphs[c]=g['policies']['degree']['report']['unresolved']
    # Prior historical incidents, each of which recommends one specialization.
    incidents={c+'/'+i:[c] for c,items in graphs.items() for i in items}
    prev=(root/'maintenance.id').read_text().strip()
    context=sha(json.dumps(graphs,sort_keys=True).encode())
    records=[]
    while True:
        r=step(prev,context,incidents,records)
        if r['next_probe']is None:break
        records.append(dict(binding=r['binding'],probe=r['next_probe'],result='unknown'))
    return dict(incidents=incidents,revision=prev,context=context,records=records)
if __name__=='__main__':
    save(base/'allocation.json',allocation())
    spec=(root/'wave4/SPEC').read_text().splitlines()
    for name in [*mods.values(),*tests.values(),'queue_bench','queue_cases','queue_verify']:
        f=name+'.py'
        (base/'base'/f).write_text(editor.read(seed,'scripts/'+f))
    for c in mods:
        t='scripts/'+tests[c]+'.py'
        packet=editor.packet(seed,{source(c):roots[c],t:classes[c]})
        save(base/'brief'/(c+'.json'),packet)
        msg=next(l for l in spec if l.startswith(c+' '))
        for p,spans in packet['windows'].items():
            msg+='\n'+p+'\n'+'\n... OMITTED ...\n'.join(s[2]for s in spans)
        (base/'brief'/c).write_text(msg)
        print(c,len(msg))
