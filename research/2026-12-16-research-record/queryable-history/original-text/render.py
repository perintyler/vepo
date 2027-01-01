"""A static lens over just the newly executed cases. No web service or external assets."""
import csv,html
from pathlib import Path
root=Path(__file__).parent
rows=list(csv.DictReader((root/'active.csv').open()))
e=html.escape
head="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Vepo · What did the next task see?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#142d32;font:16px/1.5 system-ui,sans-serif}
main{max-width:1180px;margin:auto;padding:4vw 3vw 6vw}h1,h2{letter-spacing:-.04em;line-height:1.12}
h1{font:normal clamp(34px,5vw,64px)/1.1 Georgia;margin:15px 0}h2{margin:40px 0 8px;font-size:25px}
p{max-width:80ch;margin:10px 0 16px}small,.key{font:600 12px/1.6 ui-monospace,monospace;letter-spacing:.05em;color:#466064}
a{color:#115959;text-underline-offset:3px}label{margin-right:18px;cursor:pointer}input{accent-color:#08716a}
.wrap{overflow:auto;border:1px solid #c9d3ce;border-radius:10px;background:white}table{border-spacing:0;width:100%;font-size:14px;text-align:left}
th,td{padding:10px 14px;border-bottom:1px solid #d9e1dc;min-width:128px}thead th{background:#163b40;color:white}
tbody th{min-width:185px;position:sticky;left:0;background:white}td a{display:block;text-decoration:none}td a:hover{text-decoration:underline}
td span{display:block;font-size:12px;color:#49585b}.fail{background:#ffebdf}.fail a{color:#92331d}.pass{background:#ecf7ee}.off{color:#687477}
#status:checked~section .detail,#obs:checked~section .label,#diff:checked~section tr.equal{display:none}
#obs:checked~section td{background:white}#obs:checked~section td a{color:#15383b}#obs:checked~section tbody tr:nth-child(odd) td{background:#f0f5f3}
aside{border-left:4px solid #b47522;padding:6px 16px;background:#fff7e3;margin:16px 0}footer{margin-top:28px}
</style><main><small>VEPO &nbsp; / &nbsp; INDEPENDENT EVIDENCE &nbsp; · &nbsp; 16 DEC 2026</small>
<h1>What did the next task see?</h1>
<p>Inspect 144 isolated cases from the existing Mac rental. Select any measured cell for its raw trace. Switch to assertion results to see which differences disappear when the evidence is reduced to pass or fail.</p>
<input type=radio name=mode id=obs checked><label for=obs>Observed behavior</label>
<input type=radio name=mode id=status><label for=status>Assertion results</label>
<input type=checkbox id=diff><label for=diff>Only rows with different observations</label>"""
titles={'late':'Late edit','transition63':'63 changed paths','transition64':'64 changed paths','three_reads':'Three artifact reads',
'cache_becomes_tracked':'Cache becomes tracked','land_clean':'Clean verified land','land_mutation':'Mutating check',
'one_shot_preserved_mtime_capture':'Capture · restored time','one_shot_changed_mtime_control':'Capture · time changed',
'ignored_delete':'Ignored deletion','verify_distinct_delta_isolation':'Separate task check',
'preserve':'Stale landing probe','control':'Changed-time control','queue_write':'Ordinary queue write',
'queue_preserve':'Restored-time queue write','rebase_link':'Rebase a link'}
def detail(r):
    k,v=r['probe'],r['observed']
    if k=='late':
        old,child=v.split('/')
        return ('Kept late' if old=='late' else 'Overwrote late','Refused' if child=='refused' else 'Launched · '+child)
    if k.startswith('transition'):
        return ('Correct' if r['result']=='pass' else 'Corrupted',v.split()[0]+' directory')
    if k in ('preserve','control'):
        return (v+' · exit '+r['verify_rc'],'HEAD moved' if r['moved']=='1' else 'HEAD fixed')
    if k.startswith('land_'):
        return ('HEAD moved' if r['moved']=='1' else 'Blocked','mutation '+('reported' if r['mutated']=='1' else 'flag false'))
    if k.startswith('one_shot_'):return (v,'saved source')
    if k=='ignored_delete':return (v,'tracked file')
    if k=='rebase_link':return (v,'after rebase')
    if k=='three_reads':return (v,'generated artifact')
    if v:return (v,'child read')
    return (r['result'],'fixture assertion')
def panel(title,intro,cols,probes):
    out='<section><h2>'+title+'</h2><p>'+intro+'</p><div class=wrap><table><thead><tr><th>Fixture</th>'
    for state,pool,label in cols: out+='<th>'+label+'</th>'
    out+='</tr></thead><tbody>'
    for key in probes:
        cells=[];seen=set()
        for state,pool,label in cols:
            found=[r for r in rows if (r['state'],r['pool'],r['probe'])==(state,pool,key)]
            if not found:
                cells.append('<td class=off>Unmeasured</td>')
                continue
            r,=found
            a,b=detail(r);seen.add((a,b))
            cells.append(f"""<td class="{r['result']}"><a href="{e(r['source'])}"><div class=detail>{e(a)}<span>{e(b)}</span></div><div class=label>{r['result']}</div></a></td>""")
        out+=('<tr class=equal>' if len(seen)==1 else '<tr>')+'<th>'+e(titles[key])+'</th>'+''.join(cells)+'</tr>'
    return out+'</tbody></table></div></section>'
primary=['queue_write','queue_preserve','preserve','control','verify_distinct_delta_isolation','land_mutation','land_clean','one_shot_preserved_mtime_capture','one_shot_changed_mtime_control','ignored_delete','cache_becomes_tracked','three_reads','transition63','transition64','late']
for pool,title in [('shared','01 &nbsp; Split the first fix'),('new','02 &nbsp; Give each command a fresh pool')]:
    head+=panel(title, 'B is main. C changes the CLI and MCP. O changes the projector. CO combines the production edits. Expected peer output is base.' if pool=='shared' else 'Same four executables. New pool paths avoid cross-command reuse. The stronger queue probe was run only with a shared pool.',
           [(s,pool,t) for s,t in zip(['B','C','O','CO'],['B · main','C · CLI + MCP','O · projector','CO · both'])],primary)
head+=panel('03 &nbsp; Replace reuse or repair it?', 'R and F use the same unit 07 binary. W adds unit 08. All three intentionally block clean publication. The old clean-land assertion expects success.',
            [('MPL','shared','R · reuse'),('MPL','new','F · fresh pool'),('MPLW','shared','W · checked reuse')],
            ['late','transition63','transition64','three_reads','cache_becomes_tracked','one_shot_preserved_mtime_capture','rebase_link','land_mutation','land_clean'])
head+='''<aside><b>One extra fixture</b> &nbsp; Checked reuse preserved the late bytes, refused, then launched from a different slot on one retry. <a href="retry.txt">See both attempts</a></aside>
<footer><a href="README.md">Findings</a> &nbsp; / &nbsp; <a href="active.csv">New observations</a> &nbsp; / &nbsp; <a href="archive.csv">Archived cases</a> &nbsp; / &nbsp; <a href="design.md">Decision criteria</a></footer></main></html>'''
(root/'compare.html').write_text(head)
