"""Summarize attributed native Vepo events. No prompts or tool arguments."""
import argparse, collections, json, re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
roles=json.loads((root/'BASELINE.json').read_text())['programs']
def read(path):
    if not path.is_file(): return {}
    try:
        result=json.loads(path.read_text())
        return result if isinstance(result,dict) else {'invalid':True}
    except (OSError,ValueError):
        return {'invalid':True}
def build_identity(build):
    if not isinstance(build, dict):
        return None
    sha, dirty = build.get('sha'), build.get('dirty')
    if not isinstance(sha, str) or not sha or not isinstance(dirty, bool):
        return None
    return sha, dirty

def summary(role,run):
    counts=collections.Counter()
    operations=collections.Counter()
    errors=collections.Counter()
    bypass=collections.Counter()
    parents={}
    links=[]
    builds=set()
    by_build=collections.defaultdict(lambda: dict(counts=collections.Counter(), failures=collections.Counter()))
    last=None
    lifecycle_last=None
    checkin=read(run/'checkin.json')
    receipt=read(run/'verified.json')
    launch_build=build_identity(receipt.get('build'))
    end=read(run/'exit.json')
    live=role!='sync' and run.parent.parent.name=='Runs'
    ref=roles.get(role,{}).get('ref')
    head=receipt.get('head')
    full_head=isinstance(head,str) and re.fullmatch(r'[0-9a-f]{64}',head) is not None
    revision_labels=(ref,head) if full_head else (ref,)
    labels={
        'role':(role,),
        'run':(run.name,),
        'ref':revision_labels,
        'ref_name':revision_labels,
        'delta':revision_labels,
        'delta_id':revision_labels,
    }
    read_events=set()
    wrong_labels=set()
    paths=sorted((run/'work/events').glob('*.jsonl'))+sorted((run/'lifecycle/events').glob('*.jsonl'))
    for path in paths:
        with path.open('rb') as f:
            for line in f:
                try:
                    e=json.loads(line)
                    if e.get('schema')!=1: raise ValueError()
                    k=e['kind']
                    # The Slot daemon inherits its launch environment. Include its
                    # saves and bypasses, excluding wrapper setup/teardown commands.
                    if not isinstance(k,str) or not isinstance(e['time'],str):raise ValueError()
                    if any(not isinstance(e.get(field,''),str) for field in ('command','tool','outcome','surface','op_id','parent_op_id')):raise ValueError()
                    if k=='slot_bypass' and not e.get('surface'):raise ValueError()
                    lifecycle=path.parent.parent.name=='lifecycle'
                    if lifecycle and k not in ('save','slot_bypass'):continue
                    event_build=build_identity(e.get('build'))
                    if event_build is None:raise ValueError()
                    sha,dirty=event_build
                    build_label=sha+('-dirty' if dirty else '')
                    builds.add(build_label)
                    if lifecycle:lifecycle_last=max(lifecycle_last or '',e['time'])
                    else:last=max(last or '',e['time'])
                except (ValueError,TypeError,KeyError,AttributeError):
                    counts['unreadable']+=1
                    continue
                counts[k]+=1
                by_build[build_label]['counts'][k]+=1
                if k in ('command','mcp_tool'):
                    label=e.get('command') or e.get('tool','unknown')
                    operations[label]+=1
                    if e.get('op_id'): parents[e['op_id']]=label
                if live and not lifecycle:
                    mismatches={field for field,valid in labels.items()
                                if field in e and e[field] not in valid}
                    wrong_labels.update(mismatches)
                    if not mismatches and event_build==launch_build and e.get('outcome')=='ok':
                        if k=='command' and e.get('command')=='read':
                            read_events.add('CLI')
                        if k=='mcp_tool' and e.get('tool')=='vepo_read':
                            read_events.add('MCP')
                if e.get('outcome','ok')!='ok':
                    failure=(e.get('command') or e.get('tool') or k)+'/'+e['outcome']
                    errors[failure]+=1
                    by_build[build_label]['failures'][failure]+=1
                if k=='slot_bypass':
                    links.append((e['surface'],e.get('parent_op_id')))
    for surface,parent in links:
        bypass[surface+'/'+parents.get(parent,'unlinked')]+=1
    alerts=[]
    if not receipt and role!='sync': alerts.append('unverified launch')
    if end and (end.get('code')!=0 or not end.get('head')): alerts.append('exit or readback error')
    if live:
        if not checkin:
            alerts.append('awaiting check-in')
        else:
            if (checkin.get('role'),checkin.get('ref'),checkin.get('run'))!=(role,ref,run.name) or not checkin.get('thread'):
                alerts.append('check-in mismatch')
            if not checkin.get('model') or not checkin.get('effort'):
                alerts.append('live model unknown')
            elif (checkin['model'],checkin['effort'])!=(receipt.get('model'),receipt.get('effort')):
                alerts.append('live model or effort differs')
        if not full_head or any(checkin.get(field)!=head for field in ('cli_id','mcp_id')):
            alerts.append('live revision evidence missing or mismatched')
        for surface in ('CLI','MCP'):
            if surface not in read_events:
                alerts.append('no successful '+surface+' revision read observed')
        for field in sorted(wrong_labels):
            alerts.append('work event '+field+' mismatch')
    if not last: alerts.append('no work events')
    if not counts['mcp_tool']: alerts.append('no MCP work observed')
    if not counts['command']: alerts.append('no CLI work observed')
    if counts['unreadable']: alerts.append('incomplete events')
    if receipt and launch_build is None:
        alerts.append('invalid receipt')
    elif receipt:
        sha,dirty=launch_build
        if builds-{sha+('-dirty' if dirty else '')}: alerts.append('build mismatch')
        if receipt.get('role')!=role or receipt.get('ref')!=roles.get(role,{}).get('ref'): alerts.append('role mismatch')
    return dict(role=role,run=run.name,state='fixture' if role=='sync' else ('closed' if end else 'no exit recorded'),
                last=last,last_lifecycle=lifecycle_last,checkin=checkin,counts=counts,operations=operations,failures=errors,bypasses=bypass,
                builds=sorted(builds),by_build=dict(sorted(by_build.items())),alerts=alerts,launch=receipt,exit=end)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('role',nargs='?',choices=[*roles,"sync"])
    ap.add_argument('--all',action='store_true',help='include older runs')
    ap.add_argument('--json',action='store_true')
    ap.add_argument('--tests',action='store_true',help='separate diagnostic runs only')
    args=ap.parse_args()
    base=root/'Operations'/('Tests' if args.tests else 'Runs')
    results=[]
    chosen=[args.role] if args.role else list(roles)
    if args.role=='sync' and not args.tests:ap.error('sync is a test fixture. Use --tests sync')
    if args.tests and not args.role: chosen.append('sync')
    for role in chosen:
        runs=sorted((p for p in (base/role).glob('*') if p.is_dir()),key=lambda p:p.stat().st_mtime_ns if role=='sync' else p.name)
        if not runs: results.append(dict(role=role,state='no runs'))
        for run in runs if args.all else runs[-1:]:
            results.append(summary(role,run))
    if args.json:
        print(json.dumps(results,indent=2))
        return
    for item in results:
        print(item['role'],item['state'],item.get('run',''))
        if 'counts' not in item:continue
        print('  launch',item['launch'].get('build',item['builds'] if item['role']=='sync' else 'unverified'),'last event',item['last'] or 'none')
        if item['checkin']:print('  live',item['checkin'].get('model'),item['checkin'].get('effort'))
        if item['last'] or item['last_lifecycle']:
            print('  events',dict(item['counts']),'operations',dict(item['operations']))
            print('  non-OK',dict(item['failures']),'bypasses',dict(item['bypasses']))
        if item['alerts']:print('  investigate',', '.join(item['alerts']))
if __name__=='__main__': main()
