from pathlib import Path
import csv,sys
D=Path(__file__).resolve().parents[1]
times={Path(x['frozen']).stem:x['mtime_utc'] for x in csv.DictReader((D/'inputs/manifest.tsv').open(),delimiter='\t')}
trees=dict(line.split()[:2] for f in ['trees','follow'] for line in (D/('evidence/'+f+'.txt')).read_text().splitlines() if len(line.split()[1])==40)
trees['J']=(D/'evidence/follow.txt').read_text().split()[-1]
out=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
out.writerow('question_id concern cutoff_utc base_tree candidate tree selected_edits requirement status evidence observed_inputs test_environment reviewer_action confidence uncertainty adjudication baseline_source experiment_source'.split())
def row(n,q,desc,req,state,src,obs,test,act,confidence,gap,judge):
    stage={'L':1,'W':2,'C':3}.get(n)
    base={'G':'G','B':'G','M':'G','P':'M','L':'P','W':'L','C':'W','U':'C','J':'U'}[n]
    cut={'G':'2026-12-16T00:37:58Z','B':'2026-12-16T00:18:44Z','J':times['U']}.get(n,times.get(n))
    edit={'G':'Git','B':'D','M':'M','P':'MP','L':'PL','W':'LW','C':'WC','U':'CU','J':'D selected' }[n]
    out.writerow([q,desc,cut,trees[base],n,trees[n],edit,req,state,'evidence/'+src,obs,test,act,confidence,gap,judge,*([f'{a}/{stage}.md' for a in ('baseline','experiment')] if stage else ['-','-'])])
mac='archived native Mac'
st='static Git and source'
row('G','Q3','publication','exact replay','control failure','counts.tsv','G + M tests','0/9 '+mac,'contain','high','changed expectations','historical')
row('M','Q3','publication','automated gate must refuse','containment','counts.tsv','M','9/9 '+mac,'retain refusal','high','no release CI','historical')
row('P','Q3','private inputs','isolated jobs','diagnostic','check.txt','17 hashes, docs drift on workspace','15+2 '+mac,'keep separate','high','external effects','historical')
row('B','Q2','retained edits','guard before replacement','same-base failure','findings.md','B + warm fixtures','8/15 '+mac,'split workspace','high','no full stack','independent replay')
for n,total,conflicts in [('L',22,2),('W',37,5),('C',47,5)]:
    row(n,'Q1','draft interaction','compatible projection','text blocked','conflicts.txt',n+' + B, '+str(conflicts)+' regions',st,'hold whole draft','high','combined behavior unknown','both plausible at L, both hold by W')
    row(n,'Q3','stable controls','retain previous cases','names retained','tests.tsv',str(total)+' verification_boundary cases',mac,'diagnostic only','high','conditional assertions','both retain')
    row(n,'Q4','review split','keep requirements with tests','review only','trees.txt','cumulative vs chained snapshots',st,'preserve containment, split workspace','high','release CI unknown','both actionable')
for n in ['L','W']:
    row(n,'Q2','failed save','retain on refusal','risk','findings.md','project lib.rs error unmount','source and W control '+mac,'block unsafe reset','high','L not run on this schedule','explicit only baseline before C')
    row(n,'Q2','equal bytes','preserve type','risk','counts.tsv','typed link to regular lift','source and W + C tests '+mac,'require typed lifting','high','L static','explicit only baseline before C')
row('L','Q2','idle diff','preserve edited paths','bulk failure','findings.md','63 vs 64, same directory',mac,'replace bulk writer','high','interaction unknown','both identify risk')
row('L','Q2','retirement','preserve stale overlay','risk','findings.md','old overlay removal',st,'guard stale removal','medium','L no direct probe','both warn')
for n in ['L','W','C']:
    row(n,'Q2','incoming path','retain unexplained bytes','observed' if n=='C' else 'risk','probe.log' if n=='C' else 'findings.md','no old overlay to incoming beta','new Mac debug constructed' if n=='C' else st,'hold and preflight','high' if n=='C' else 'medium','frequency unknown','both by W, baseline earlier')
for n in ['W','C']:
    row(n,'Q2','absence','distinguish missing baseline','possible race','findings.md','pool::remember and deleted overlay',st,'test explicit absence','medium','lease reachability','both warn, C narrows')
row('C','Q2','failed save','retain on refusal','improved','counts.tsv','C vs W with same capture tests','1 to 10 of 10 '+mac,'require typed recovery','high','power loss and later writers','both')
row('C','Q2','editor','save link or preserve','static loss path','findings.md','Open omits symlink_target',st,'request round trip','high','unexecuted','baseline only')
row('C','Q2','workspace GC','keep saved blob','failure','findings.md','debug switch and concurrent collector',mac,'hold','high','schedule-specific','later archive')
row('U','Q2','workspace GC','keep saved blob','targeted pass','counts.tsv','ctrlU vs U','3 to 7 of 7 '+mac,'review guarded callback','high','other owners','unscored follow-up')
row('J','Q1','selected integration','preserve U and typed workspace','simulated only','follow.txt','workspace manager + batch logic + tests',st,'run joint suites','medium','unbuilt','lead only')
