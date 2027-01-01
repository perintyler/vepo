"""Generate a static local reader from the verified synthetic exercise."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render():
    data = json.loads((HERE / "decision.json").read_text())
    return TEMPLATE.replace("DATA_HERE", json.dumps(data, separators=(",",":")).replace("<","\\u003c"))


TEMPLATE = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Can we undo this line?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5ef;color:#172d30;font:16px/1.5 system-ui,sans-serif}main{max-width:960px;margin:auto;padding:30px 20px 44px}h1,h2{font-family:Georgia,serif;line-height:1.12;font-weight:500}h1{font-size:clamp(36px,6vw,62px);margin:16px 0}h2{font-size:26px;margin:0 0 10px}section{border-top:1px solid #adbbb3;padding:22px 0}p{margin:.55em 0;max-width:78ch}.kicker,small{font:600 12px/1.4 system-ui;letter-spacing:.08em;text-transform:uppercase;color:#496461}code{font:15px/1.5 monospace}a{color:#145e55}select{max-width:100%;background:white;color:inherit;font:inherit;border:1px solid #526766;padding:8px;border-radius:5px;margin:4px 0}label{display:inline-block;margin:4px 12px 4px 0}input{accent-color:#155448}.wrap{overflow:auto}table{width:100%;border-collapse:collapse;margin:14px 0;background:#fffefa;font-variant-numeric:tabular-nums}th,td{padding:9px;text-align:center;border-bottom:1px solid #dde1da}th:first-child,td:first-child{text-align:left}th{font-weight:550}thead{background:#e3e9e3}td.bad,.bad{color:#813820;background:#fae5d8}td.good,.good{color:#105447;background:#d9efe5}.banner{font-size:18px;font-weight:550;border-left:4px solid currentColor;padding:12px 16px}.choices{display:flex;flex-wrap:wrap;gap:6px}#columns label{background:white;border:1px solid #adbbb3;padding:6px 12px;border-radius:4px;margin-right:4px}button{font:inherit;border:1px solid #49726a;color:#124d45;background:#ecf3eb;padding:7px 12px;border-radius:4px;cursor:pointer}button:hover{background:#dde7dc}#pairs{color:#405553}footer{font-size:14px}strong{font-weight:650}@media(max-width:550px){th,td{font-size:14px;padding:6px}main{padding:21px 14px}code{font-size:13px}}
</style>
<main>
<div class="kicker">Review exercise &nbsp; / &nbsp; Synthetic data &nbsp; / &nbsp; 16 Dec 2026</div>
<h1>Can we undo this line?</h1>
<p>Two agents independently wrote <code>return min(1, max(0, x))</code>. Ada asked for a floor at zero. Bo asked for a cap at one. A council decision also required the cap. The review covered the public function and its tests together.</p>
<section>
<h2>1. Change the date, keep the code</h2>
<label for="at">Evaluate the requirements</label>
<select id="at">
<option value="6/6">At approval · known then</option>
<option value="6/12">At approval · corrected later</option>
<option value="8/8">At reversal · before notice</option>
<option value="8/9">At reversal · after notice</option>
<option value="10/12" selected>After Bo withdrew the cap</option>
</select>
<div aria-live="polite">
<p id="basis"></p><p id="note"></p>
<p id="action" class="banner"></p>
<div class="wrap"><table id="outcomes"></table></div>
</div>
<p>Each column is an input. Rows show new toy observations compared with the selected policy, even for older dates. The original reviewer had results only at −1 and 2 on an earlier suite. These five inputs exhaust the exercise domain.</p>
</section>
<section>
<h2>2. Which examples would change your mind?</h2>
<p>Pick inputs to distinguish alternatives by their outputs. <strong>special3</strong> behaves like floor except at 3. <strong>special4</strong> differs only outside this domain. <strong>rewrite</strong> is a conditional implementation of floor.</p>
<label for="mode">Compare</label><select id="mode">
<option value="core_cover">Four original choices</option>
<option value="expanded_cover" selected>All seven alternatives</option>
<option value="against_floor">Only rivals of floor</option></select>
<div id="columns"></div>
<div class="choices"><button id="minimum">Use a smallest set</button><button id="all">Check all five inputs</button><button id="clear">Clear</button></div>
<div aria-live="polite"><p id="summary"></p><p id="pairs"></p><p id="mutant" class="banner"></p></div>
</section>
<section>
<h2>3. Should we update the copy?</h2>
<p>A preview has identical text. The model reported 0.98 certainty that the same rule applies. Its summary quotes the same source. The reader disputes the scope.</p>
<label for="binding">Evidence</label>
<select id="binding"><option value="copy">Copy after withdrawal of the claim</option><option value="binding_with_dispute">Owner confirms, dispute open</option><option value="binding_resolved">Owner confirms, dispute resolved</option></select>
<p aria-live="polite" id="scope"></p>
</section>
<footer><a href="walkthrough.md">Methods and limits</a> · <a href="experiments/decision.json">Computed evidence</a> · All data stays in this file. No external requests.</footer>
</main>
<script>
const r=DATA_HERE;
const $=id=>document.getElementById(id);
const core=['raw','cap','clamp','floor'];
function timeline(){
  const t=r['valid/known'][$('at').value], conflict=t.expected.some(a=>a.length>1);
  $('basis').textContent='Effective / known ticks '+$('at').value+'  ·  '+t.goals.join(' + ');
  $('note').textContent=t.note[0]==='note@1'?'Original note — Keep existing boundaries.':'Corrected note — Public entry only.';
  $('action').className='banner '+(conflict?'bad':'good');
  $('action').textContent=conflict?'Resolve B and ADR@2 first. They demand different answers above one.':
    t.goals.includes('ADR@2')?'Remove only the upper cap. Raw loses the floor, while clamp still truncates overflow.':'Keep clamp. Both bounds are required.';
  let rows='<thead><tr><th>Input x</th>'+r.domain.map(x=>'<th>'+x+'</th>').join('')+'<th>Result</th></tr></thead><tbody><tr><th>Required</th>'+t.expected.map(a=>'<td>'+a.join(' or ')+'</td>').join('')+'<td>—</td></tr>';
  for(const n of core){
    const cells=r.probes[n].map((y,i)=>t.expected[i].length===1 && t.expected[i][0]===y);
    rows+='<tr><th>'+n+'</th>'+r.probes[n].map((y,i)=>'<td class="'+(cells[i]?'good':'bad')+'">'+y+'</td>').join('')+'<td>'+(conflict?'Conflict':cells.every(Boolean)?'Pass':'Reject')+'</td></tr>';
  }
  $('outcomes').innerHTML=rows+'</tbody>';
}
$('columns').innerHTML=r.domain.map(x=>'<label><input type="checkbox" value="'+x+'"> '+x+'</label>').join('');
const boxes=Array.from(document.querySelectorAll('#columns input'));
function choose(xs){boxes.forEach(b=>b.checked=xs.includes(+b.value)); compare()}
function compare(){
  const mode=$('mode').value, choices=mode==='core_cover'?core:Object.keys(r.probes);
  const idx=boxes.map((b,i)=>b.checked?i:-1).filter(i=>i>=0);
  let missed=[], total=0, fixed=0;
  for(let i=0;i<choices.length;i++)for(let j=i+1;j<choices.length;j++){
    const a=choices[i],b=choices[j];
    if(mode==='against_floor' && ![a,b].includes('floor')) continue;
    const differs=k=>r.probes[a][k]!==r.probes[b][k];
    if(!r.domain.some((_,k)=>differs(k))){fixed++;continue}
    total++; if(!idx.some(differs)) missed.push(a+' / '+b);
  }
  $('summary').textContent=(total-missed.length)+' of '+total+' distinguishable pairs separated. '+fixed+' pairs agree across the whole domain.';
  $('pairs').textContent=missed.length?'Still confounded — '+missed.join(', '):'Every separable pair in this comparison has a witness.';
  const catches=r.mutant_fails_at.some(x=>idx.includes(r.domain.indexOf(x)));
  $('mutant').className='banner '+(catches?'good':'bad');
  $('mutant').textContent=catches?'The extra input 1 catches a new faulty version that returns 0 there.':'A new faulty version returns 0 at 1. Your selected examples cannot distinguish it from floor.';
}
function binding(){
  const key=$('binding').value, s=key==='copy'?r.copy['12']:r[key];
  $('scope').textContent=s.action==='ask owner'?'Ask the owner to resolve scope before changing preview.':'Evaluate the separate copy against the contract. Approval still requires evidence.';
}
$('at').onchange=timeline;
$('mode').onchange=()=>choose(r[$('mode').value].questions);
$('columns').onchange=compare;
$('minimum').onclick=$('mode').onchange;
$('all').onclick=()=>choose(r.domain);
$('clear').onclick=()=>choose([]);
$('binding').onchange=binding;
timeline(); $('mode').onchange(); binding();
</script></html>
"""

if __name__ == "__main__":
    print(render(), end="")
