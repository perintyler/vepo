"""Reconstruct a 30 minute interval matching the quoted aggregate. Only aggregate outputs are saved."""
from pathlib import Path
import datetime as dt, math, collections, json
a,b="2026-12-15T22:31:08Z","2026-12-15T23:01:08Z"
events=[json.loads(line) for line in (Path.home()/".local/share/vepo/events/2026-12-15.jsonl").read_text().splitlines()]
events=[e for e in events if e['build']['sha'].startswith(('9ce89b2','3d6ccde')) and dt.datetime.fromisoformat(a.replace('Z','+00:00'))<=dt.datetime.fromisoformat(e['time'].replace('Z','+00:00'))<dt.datetime.fromisoformat(b.replace('Z','+00:00'))]
runs=[e for e in events if e["kind"]=="run"]
warm=[r for r in runs if r['warmth']=='warm' and not r['leased']]
commands={e['op_id']:e['command'] for e in events if e['kind']=='command'}
def dist(val):
 v=sorted(val)
 return [round(v[math.ceil(len(v)*p/100)-1]/1e6,4) for p in (50,95)]+[round(sum(v)/1e6,3)]
def group(rs):
 overhead=[max(r['total_us']-r['exec_us'],0) for r in rs]
 mount=[r['mount_us'] for r in rs]
 return dict(n=len(rs),overhead=dist(overhead),mount=dist(mount),remainder=dist([o-m for o,m in zip(overhead,mount)]),mount_pct=round(100*sum(mount)/sum(overhead),1),parents=collections.Counter(commands.get(e.get("parent_op_id"),"unmatched") for e in rs),exit=collections.Counter(e['exit_class'] for e in rs),repos=len(set(e.get('repo_id') for e in rs)))
report=dict(recorded_at=dt.datetime.now(dt.timezone.utc).isoformat(), window=[a,b],note="Reconstructed matching window, exact original endpoints unknown. Durations are nearest-rank p50, p95, and sum in seconds. Summed process time can overlap. Remainder is total minus exec minus mount, not specific to unmount.",events=len(events), saves=collections.Counter(e['outcome'] for e in events if e['kind']=='save'),leased=sum(e['leased'] for e in runs),warm=group(warm),capture_on=group([e for e in warm if e['capture']]),capture_off=group([e for e in warm if not e['capture']]),by_build={sha:group([e for e in warm if e['build']['sha'].startswith(sha)]) for sha in ('9ce89b2','3d6ccde')})
Path(__file__).with_name("report.json").write_text(json.dumps(report,indent=2)+"\n")
print(report)
