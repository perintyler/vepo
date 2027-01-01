"""Rebuild the standalone workday explorer and summary CSV from local remote-run archives."""
from pathlib import Path
import csv
import collections
import hashlib
import json
import math
import statistics as stats

ROOT = Path(__file__).resolve().parent
known = {hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/"harness").glob("*.py")}
groups = collections.defaultdict(list)
excluded = []
for folder in ("mac", "linux"):
    for path in sorted((ROOT/folder).glob("*.jsonl")):
        if "smoke" in path.stem: continue
        batch = [json.loads(line) for line in path.read_text().splitlines()]
        if not batch or "method" not in batch[0]: continue
        for row in batch:
            why = row.get("failure") or ("noisy" if row["guard"]["noisy"] else None)
            if row["script"] not in known: raise ValueError(path)
            if why:
                excluded.append([folder,path.name,row["method"],row["n"],why])
                continue
            n = row["n"]
            assert len(row["prime"]) == n
            width = min(2,n)
            visits = row["steps"]
            assert all(t["task"]==(i//(width*2)*width + i%width)%n for i,t in enumerate(visits))
            assert row["vepo"].endswith("clean)")
            assert row["directories"] == (n if row["method"] in ("retained","jj","wt") else width)
            key = (folder,path.stem,row["fixture"],row.get("execute",False),n,row["method"])
            groups[key].append(row)
def med(values):
    values = [x for x in values if x is not None]
    return round(stats.median(values),2) if values else None
def p95(values):
    return round(sorted(values)[math.ceil(.95*len(values))-1],2) if values else None
rows = []
for (machine,batch,repo,exe,n,method), rs in groups.items():
    visits = [s for r in rs for s in r["steps"]]
    resume = [s["ready_ms"] for s in visits if not s["same"]]
    same = [s["ready_ms"] for s in visits if s["same"]]
    def metric(k):
        return med([(r.get("resources") or {}).get(k) for r in rs])
    idle = metric("idle_rss_kb")
    peak = metric("peak_rss_kb")
    rows.append(dict(machine=machine,batch=batch,fixture=repo,execute=exe,tasks=n,method=method,
                     runs=len(rs),switches=len(resume),same_ms=med(same),resume_ms=med(resume),
                     resume_p95=p95(resume),setup_s=med([r["setup_ms"]/1000 for r in rs]),
                     foreground_s=med([(r["setup_ms"]+sum(t["ready_ms"] for t in r["steps"]))/1000 for r in rs]),
                     elapsed_s=med([r["elapsed_s"] for r in rs]),disk_MB=med([r["steady_bytes"]/1e6 for r in rs]),
                     peak_disk_MB=med([r["peak_sample_bytes"]/1e6 for r in rs]),
                     idle_MB=round(idle/1000,1) if idle is not None else None,
                     peak_MB=round(peak/1000,1) if peak is not None else None,
                     detached_CPU_s=metric("detached_cpu_s"),monitor=rs[0]["monitor"],
                     directories=rs[0]["directories"],load=med([r["load"][0] for r in rs])))
with (ROOT/"summary.csv").open("w") as out:
    w = csv.DictWriter(out, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
(ROOT/"excluded.json").write_text(json.dumps(excluded,indent=2))
print(len(rows), "groups,",sum(r["runs"] for r in rows),"complete rows,",len(excluded),"excluded")
html = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Vepo · Workday pilot</title>
<style>
*{box-sizing:border-box} body{font:16px/1.5 system-ui;color:#183334;background:#f4f5ef;margin:4% auto;max-width:1220px;padding:0 24px}
h1{font-size:clamp(34px,5vw,64px);line-height:1.08;letter-spacing:-.05em;margin:18px 0}
h2{font-size:19px;letter-spacing:-.03em} p{max-width:800px}
small{letter-spacing:.13em;color:#476760;font-weight:700}
label{display:flex;flex-direction:column;gap:6px;font-size:14px}
select{font:inherit;background:white;padding:10px 14px;border:1px solid #b5c7bf;border-radius:6px;color:inherit}
header{display:flex;gap:16px;flex-wrap:wrap;padding:20px 0}
article,section{background:white;border-radius:12px;border:1px solid #dee6e0;padding:22px;margin-top:16px;overflow:auto}
.row{display:grid;grid-template-columns:140px 1fr 92px;gap:10px;align-items:center;margin:10px 0;font-size:14px}
.row span:last-child{text-align:right;font-variant-numeric:tabular-nums}
.bar{height:22px;border-radius:3px;background:#d1a161}.v{background:#127d72}
table{border-collapse:collapse;font-size:14px;width:100%;font-variant-numeric:tabular-nums;white-space:nowrap}
th,td{text-align:right;padding:9px 12px;border-bottom:1px solid #e3e8e0} th:first-child,td:first-child{text-align:left}th{font-size:13px;color:#476760}
footer{font-size:14px;color:#4c635e;margin-top:24px}
@media(max-width:550px){.row{grid-template-columns:95px 1fr 65px}body{padding:0 12px}}
</style>
<small>VEPO &nbsp; / &nbsp; REMOTE PILOT &nbsp; / &nbsp; 16 DEC 2026 UTC</small>
<h1>What does it cost to return<br>to a parked task?</h1>
<p>One operator rotates between two active directories. Retained methods keep a directory for each task. Choose a remote run, task count and metric to compare the tradeoff.</p>
<header><label>Remote run<select id=batch></select></label><label>Tasks<select id=tasks></select></label><label>Metric<select id=metric></select></label></header>
<article><h2 id=title></h2><div id=chart></div><p id=note></p></article>
<section><table><thead><tr><th>Method<th>Dirs<th>Setup s<th>Foreground s<th>Same ms<th>Return ms<th>p95 ms<th>Disk MB<th>Idle MB<th>Elapsed s<th>Runs<th>Returns</tr></thead><tbody id=body></tbody></table></section>
<footer><p>Median visits in each group. p95 uses only parked returns. Foreground sums setup and timed visits. Compare within a schedule. Elapsed time includes verification, setup and disposal. Disk is sampled volume growth and can be noisy. Noisy or failed rows are excluded. Dashes indicate unavailable data. The one-task calibration has one directory.</p>
<p>Plain Git recycles checkouts using local commits. Matched runs leave the primary checkout alone. Other Git recycling runs use it for one worker. Recycled Git adds filesystem monitoring and tuning. Live Vepo syncs and forks worker refs. Source checks validate a task-specific edit and a separate read. Execution runs add a CRC generator, a Vue module probe or a ripgrep build. These exploratory measurements cover the selected paths only.</p></footer>
<script>
const data=DATASET;
const el=id=>document.getElementById(id), runs=el("batch"), tasks=el("tasks"), metric=el("metric");
const metrics={resume_ms:"Parked return · median ms",resume_p95:"Parked return · p95 ms",same_ms:"Same task · median ms",disk_MB:"Disk growth · MB",setup_s:"First visits · seconds",foreground_s:"Setup and scheduled visits · seconds",elapsed_s:"Entire run · seconds",peak_MB:"Peak sampled RSS · MB",idle_MB:"Idle sampled RSS · MB",detached_CPU_s:"Background CPU · seconds"};
const names={live:"Vepo live",vepo:"Vepo",retained:"Retained Git",plain:"Plain Git",recycled:"Recycled Git",sparse:"Sparse Git",jj:"jj",wt:"Worktrunk"};
const run=r=>(r.machine=="mac"?"macOS":"Linux")+" / "+r.batch;
for(const label of new Set(data.map(run)))runs.add(new Option(label,label))
for(const [k,v] of Object.entries(metrics))metric.add(new Option(v,k));
function refresh(){const choices=[...new Set(data.filter(r=>run(r)==runs.value).map(r=>r.tasks))].sort((a,b)=>b-a); tasks.replaceChildren(...choices.map(n=>new Option(n,n))); draw()}
function draw(){const k=metric.value;const rows=data.filter(r=>run(r)==runs.value&&r.tasks==tasks.value).sort((a,b)=>(a[k]??Infinity)-(b[k]??Infinity));const max=Math.max(.01,...rows.map(r=>r[k]??0));
el("title").textContent=metrics[k];
el("chart").innerHTML=rows.map(r=>'<div class=row><span>'+names[r.method]+'</span><div class="bar '+(["vepo","live"].includes(r.method)?"v":"")+'" style="width:'+Math.max(0,r[k]*100/max)+'%"></div><span>'+(r[k]??'—')+'</span></div>').join("");
el("note").textContent=(rows[0].execute?"Executed code":"Source readback")+" · "+rows[0].fixture+" · "+(rows[0].tasks<=2?"No reassignments at this task count.":k==="disk_MB"?"Volume changes are estimates. Sparse Git can shrink the original checkout.":"Lower values are better.");
el("body").innerHTML=rows.map(r=>'<tr><td>'+names[r.method]+['directories','setup_s','foreground_s','same_ms','resume_ms','resume_p95','disk_MB','idle_MB','elapsed_s','runs','switches'].map(x=>'<td>'+(r[x]??"—")).join("")+'</tr>').join("")}
runs.onchange=refresh;tasks.onchange=metric.onchange=draw;runs.value="Linux / trial-linux";refresh();
</script></html>"""
(ROOT/"workday.html").write_text(html.replace("DATASET",json.dumps(rows)))
