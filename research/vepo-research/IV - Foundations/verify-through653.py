"""Check the continuation's frozen records and read immutable sources from the Slot."""
from pathlib import Path
import csv, hashlib, json, subprocess, sys

if not __debug__:
    raise RuntimeError("requires assertions")
here=Path(__file__).resolve().parent
ex=here/"Experiments"
head="4a266aec0fa7c56cdc20fdff2ed739153f62ca624b816702e48a7c70f8e648c4"
folders={int(d.name.split("-")[0][1:]):d for d in ex.glob("F*-*")
         if d.name.split("-")[0][1:].isdigit() and 8<=int(d.name.split("-")[0][1:])<=653}
assert set(folders)==set(range(8,654))
def verify(d,lines):
    for line in lines:
        digest,name=line.split("  ",1)
        assert Path(name).name==name
        assert hashlib.sha256((d/name).read_bytes()).hexdigest()==digest, (d,name)

for number,d in sorted(folders.items()):
    verify(d,(d/"FREEZE").read_text().splitlines()[1:])
    verify(d,(d/"EVIDENCE.sha256").read_text().splitlines())
    if number==477:
        verify(d,(d/"ERRATUM.sha256").read_text().splitlines())
        assert hashlib.sha256((d/"ERRATUM.md").read_bytes()).hexdigest()=="47dc33fb53007a805daa0a833c97302cc8e15eab47ed33fc59fe5121fdee4836"
    if number==450:
        verify(d,(d/"ERRATUM.sha256").read_text().splitlines())
        assert hashlib.sha256((d/"ERRATUM.md").read_bytes()).hexdigest()=="6d02099d861542ac98757194ac335de21b8e7c34333969f19f7f1f60e07c8557"
    if number==303:
        verify(d,(d/"SUPPLEMENT.sha256").read_text().splitlines())
    if number==222:
        verify(d,(d/"ERRATUM.sha256").read_text().splitlines())
        assert hashlib.sha256((d/"ERRATUM.md").read_bytes()).hexdigest()=="3541cbdffbfea25bf56899ba4438bf0d5ced075256463d43baf145ddf330933c"
    if number==193:
        for name in ('DEADLINE.sha256','ERRATUM.sha256'):
            verify(d,(d/name).read_text().splitlines())
        assert (d/"ERRATUM.md").read_bytes()==(folders[194]/"review.md").read_bytes()
    if number==114:
        verify(d,(d/"CORRECTED.sha256").read_text().splitlines())
    if number==52:
        verify(d,(d/"EXTENDED.sha256").read_text().splitlines())
    print("evidence",d.name,flush=True)
for n in range(1,18):
    record=json.loads((here/"Outbox"/f"round-{n:03}.json").read_text())
    assert record["role"]=="foundations" and record["round"]==n
    report=(ex/record["run"]/"REPORT.md").read_bytes()
    assert hashlib.sha256(report).hexdigest()==record["sha256"]
    if n<=16:
        subprocess.run([sys.executable,"-B",here.parent/"Tools/exchange.py","check",str(n)],check=True)
        assert (here.parent/"Exchange"/f"round-{n:03}"/"foundations.md").read_bytes()==report
rows=list(csv.reader((here/"LEDGER.csv").open()))
for r in rows[1:]:
    assert len(r)==len(rows[0]) and (here/r[-1]).is_file(), r
print("ledger rows",len(rows)-1)
items={9:"capacity.py",10:"native_trial.py portfolio.py test_capacity.py README.md",
       12:"allocation.py test_allocation.py ALLOCATION.md",13:"signals.py test_signals.py SIGNALS.md",
       14:"moments.py test_moments.py MOMENTS.md",15:"sampling.py test_sampling.py SAMPLING.md",
       17:"outages.py test_outages.py OUTAGES.md",20:"policy.py test_policy.py POLICY.md",23:"guards.py test_guards.py GUARDS.md",25:"packing.py test_packing.py PACKING.md",26:"anonymous.py test_anonymous.py ANONYMOUS.md",29:"feedback.py test_feedback.py FEEDBACK.md",30:"cells.py test_cells.py CELLS.md",33:"bundles.py test_bundles.py BUNDLES.md"}
items[39]="grid.py test_grid.py GRID.md"
items[41]="diversity.py test_diversity.py DIVERSITY.md"
items[45]="trace_pairs.py test_trace_pairs.py TRACE_PAIRS.md"
items[49]="safe_pair.py test_safe_pair.py SAFE_PAIR.md"
items[51]="safe_batch.py test_safe_batch.py SAFE_BATCH.md"
items[54]="frontier.py test_frontier.py FRONTIER.md"
items[59]="segments.py test_segments.py SEGMENTS.md"
items[60]="support.py test_support.py SUPPORT.md"
items[62]="learned.py test_learned.py LEARNED.md"
items[69]="receipts.py test_receipts.py RECEIPTS.md"
items[74]="planner.py test_planner.py PLANNER.md"
items[77]="offsets.py test_offsets.py OFFSETS.md"
items[87]="information.py test_information.py INFORMATION.md"
items[90]="audit.py test_audit.py AUDIT.md"
items[97]="visibility.py test_visibility.py VISIBILITY.md"
items[105]="triple_setup.py test_triple_setup.py TRIPLE_SETUP.md"
items[111]="ancestry.py test_ancestry.py ANCESTRY.md"
items[122]="wave_game.py test_wave_game.py WAVE_GAME.md"
items[128]="joint.py test_joint.py JOINT.md"
items[134]="inspection.py test_inspection.py INSPECTION.md"
items[142]="provenance.py test_provenance.py PROVENANCE.md"
items[149]="reads.py test_reads.py READS.md"
items[159]="streaks.py test_streaks.py STREAKS.md"
items[165]="routes.py test_routes.py ROUTES.md"
items[175]="witness.py test_witness.py WITNESS.md"
items[186]="alternatives.py test_alternatives.py ALTERNATIVES.md"
items[191]="directed.py test_directed.py DIRECTED.md"
items[194]="switch.py test_switch.py SWITCH.md"
items[200]="summaries.py test_summaries.py SUMMARIES.md"
items[207]="permutation.py test_permutation.py PERMUTATION.md"
items[210]="certify.py test_certify.py CERTIFY.md"
items[215]="witness_plan.py test_witness_plan.py WITNESS_PLAN.md"
items[223]="calibration.py test_calibration.py CALIBRATION.md"
items[233]="histories.py test_histories.py HISTORIES.md"
items[268]="explanations.py test_explanations.py EXPLANATIONS.md"
items[264]="batches.py test_batches.py BATCHES.md"
items[257]="passing.py test_passing.py PASSING.md"
items[250]="reordering.py test_reordering.py REORDERING.md"
items[244]="probes.py test_probes.py PROBES.md"
items[238]="staging.py test_staging.py STAGING.md"
items[279]="interleaving.py test_interleaving.py INTERLEAVING.md"
prior="b6a6b4a399e4acc431264da63ed6805049dfc92e2bd7ae39fe269fdb24fddf32"
for name in items[279].split():
    path="research/foundations/"+name
    r=json.loads(subprocess.check_output(["vepo","read",prior,path,"--json"]))
    assert r["delta_id"]==prior and r["executable"] is False
    assert r["content"].encode()==(folders[277]/name).read_bytes()
items[283]=items.pop(279)
items[287]="interpolation.py test_interpolation.py INTERPOLATION.md"
prior="e397d65f7ccef57a7f633feb59c58df802c5a49286f294288d813bcec84dd46b"
for name in items[283].split():
    path="research/foundations/"+name
    r=json.loads(subprocess.check_output(["vepo","read",prior,path,"--json"]))
    assert r["delta_id"]==prior and r["executable"] is False
    assert r["content"].encode()==(folders[279]/name).read_bytes()
items[296]="obligations.py test_obligations.py OBLIGATIONS.md"
items[303]="certainty.py test_certainty.py CERTAINTY.md"
items[308]="batch_learning.py test_batch_learning.py BATCH_LEARNING.md"
items[314]="omissions.py test_omissions.py OMISSIONS.md"
items[322]="erasure.py test_erasure.py ERASURE.md"
items[333]="insurance.py test_insurance.py INSURANCE.md"
items[339]="quota.py test_quota.py QUOTA.md"
items[346]="pair_gate.py test_pair_gate.py PAIR_GATE.md"
items[348]="round_plan.py test_round_plan.py ROUND_PLAN.md"
items[349]="round_optimum.py test_round_optimum.py ROUND_OPTIMUM.md"
items[361]="routing.py test_routing.py ROUTING.md"
items[370]="probe_curve.py test_probe_curve.py PROBE_CURVE.md"
items[378]="worker_capacity.py test_worker_capacity.py WORKER_CAPACITY.md"
items[391]="experiment_gap.py test_experiment_gap.py EXPERIMENT_GAP.md"
items[403]="split_tests.py test_split_tests.py SPLIT_TESTS.md"
items[411]="split_policy.py test_split_policy.py SPLIT_POLICY.md"
items[420]="edit_index.py test_edit_index.py EDIT_INDEX.md"
items[429]="transaction_lanes.py test_transaction_lanes.py TRANSACTION_LANES.md"
items[440]="triple_lanes.py test_triple_lanes.py TRIPLE_LANES.md"
items[445]="full_triples.py test_full_triples.py FULL_TRIPLES.md"
parent444="148a3f3c095fb41ccaae44be873a849c453a7098855b00c58b04fc0f9384be60"
for name in items[445].split():
    path="research/foundations/"+name
    r=json.loads(subprocess.check_output(["vepo","read",parent444,path,"--json"]))
    assert r["delta_id"]==parent444 and r["path"]==path and r["executable"] is False
    assert r["content"].encode()==(folders[444]/name).read_bytes(),path
items[455]="degree_factor.py test_degree_factor.py DEGREE_FACTOR.md"
items[456]="change_plan.py test_change_plan.py CHANGE_PLAN.md"
items[462]="triad_plan.py test_triad_plan.py TRIAD_PLAN.md"
items[474]="revision_layout.py test_revision_layout.py REVISION_LAYOUT.md"
items[485]="forecast_plan.py test_forecast_plan.py FORECAST_PLAN.md"
items[490]="panel_price.py test_panel_price.py PANEL_PRICE.md"
items[498]="stopped_price.py test_stopped_price.py STOPPED_PRICE.md"
items[508]="agreement_design.py test_agreement_design.py AGREEMENT_DESIGN.md"
items[514]="moment_panel.py test_moment_panel.py MOMENT_PANEL.md"
items[521]="signed_probe.py test_signed_probe.py SIGNED_PROBE.md"
items[526]="pair_design.py test_pair_design.py PAIR_DESIGN.md"
items[530]="grid_filters.py test_grid_filters.py GRID_FILTERS.md"
items[537]="reuse_waves.py test_reuse_waves.py REUSE_WAVES.md"
items[545]="chain_inspection.py test_chain_inspection.py CHAIN_INSPECTION.md"
items[550]="page_chains.py test_page_chains.py PAGE_CHAINS.md"
items[558]="page_deadline.py test_page_deadline.py PAGE_DEADLINE.md"
items[562]="page_cover.py test_page_cover.py PAGE_COVER.md"
items[568]="density_guard.py test_density_guard.py DENSITY_GUARD.md"
items[573]="chain_learner.py test_chain_learner.py CHAIN_LEARNER.md"
items[579]="portfolio_fit.py test_portfolio_fit.py PORTFOLIO_FIT.md"
items[582]="team_inspection.py test_team_inspection.py TEAM_INSPECTION.md"
items[593]="tree_fit.py test_tree_fit.py TREE_FIT.md"
items[603]="change_point.py test_change_point.py CHANGE_POINT.md"
items[612]="snapshot_panel.py test_snapshot_panel.py SNAPSHOT_PANEL.md"
items[619]="anchor_audit.py test_anchor_audit.py ANCHOR_AUDIT.md"
items[625]="pilot_audit.py test_pilot_audit.py PILOT_AUDIT.md"
items[630]="matching_policy.py test_matching_policy.py MATCHING_POLICY.md"
items[636]="local_panel.py test_local_panel.py LOCAL_PANEL.md"
items[648]="two_change.py test_two_change.py TWO_CHANGE.md"
assert sum(len(names.split()) for names in items.values())==314
for i,names in items.items():
    for name in names.split():
        path="research/foundations/"+name
        r=json.loads(subprocess.check_output(["vepo","read",head,path,"--json"]))
        assert r["delta_id"]==head and r["path"]==path and r["executable"] is False
        assert r["content"].encode()==(folders[i]/name).read_bytes(),path
print("314 immutable paths verified",head,flush=True)
jobs=[(8,"check.py","results.txt"),(10,"validate.py","validated-final.txt","final.log"),
      (11,"replay.py","second.txt"),(12,"ratio.py","ratio.txt"),(13,"replay.py","results.txt"),
      (14,"replay.py","first.txt"),(14,"rank.py","rank.txt"),(15,"replay.py","first.txt"),
      (16,"replay.py","results.txt"),(17,"replay.py","final.txt"),(19,"ensemble.py","first.txt"),(20,"oracle.py","oracle.txt"),(21,"audit.py","first.txt"),(22,"many.py","first.txt"),(23,"check.py","first.txt"),(24,"cross.py","first.txt"),(24,"fixed.py","fixed.txt"),(25,"independent.py","oracle.txt")]
jobs.extend([(26,"check.py","first.txt"),(26,"window.py","window.txt"),(27,"code.py","first.txt"),(28,"tilt.py","first.txt"),(29,"check.py","first.txt")])
jobs.extend([(30,"check.py","first.txt"),(31,"cut.py","first.txt"),(31,"reverse.py","reverse.txt"),(33,"check.py","first.txt")])
jobs.extend([(34,"verify.py","verified.txt"),(37,"half.py","first.txt"),(38,"rate.py","first.txt"),(39,"verified.py","verified.txt"),(40,"check.py","first.txt"),(40,"position.py","position.txt"),(41,"check.py","first.txt")])
jobs.extend([(42,"verify.py","first.txt"),(43,"verify.py","first.txt"),(44,"verify.py","first.txt"),(44,"multi.py","multi.txt"),(45,"verify.py","first.txt"),(46,"search.py","search.txt"),(46,"verify.py","first.txt"),(47,"verify.py","first.txt"),(48,"verify.py","first.txt"),(48,"waves.py","waves.txt"),(49,"verify.py","first.txt")])
jobs.extend([(50,"verify.py","first.txt"),(51,"verify.py","first.txt"),(52,"verify.py","first.txt"),(52,"star.py","star.txt"),(53,"verify.py","first.txt"),(54,"verify.py","first.txt")])
if "--extended" in sys.argv:
    jobs.extend([(9,"replay.py","results.txt"),(12,"check.py","check.txt"),(15,"pair.py","pair.txt")])
import os
os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
if "--recent" in sys.argv: jobs=[]
jobs.extend([(55,"corrected.py","second.txt"),(56,"verify.py","first.txt"),(58,"verify.py","first.txt"),(59,"verify.py","first.txt"),(60,"verify.py","first.txt"),(60,"sharp.py","sharp.txt"),(61,"corrected.py","second.txt"),(62,"verify.py","second.txt"),(63,"verify.py","first.txt"),(63,"extra.py","extra.txt")])
jobs.extend((n,"verify.py","first.txt") for n in range(64,69))
if "--recent" in sys.argv: jobs=[]
jobs.extend((i,"verify.py","first.txt") for i in (69,70,71,72,73,75,77))
jobs.extend((i,"corrected.py","second.txt") for i in (74,76))
if "--recent" in sys.argv: jobs=[]
jobs.extend((i,"verify.py","first.txt") for i in (79,80,81,82,84,85,86))
jobs.extend([(78,"upper.py","second.txt"),(83,"remainder.py","second.txt"),(87,"corrected.py","second.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(88,"verify.py","first.txt"),(88,"upper.py","second.txt"),(89,"verify.py","first.txt"),
             (91,"verify.py","first.txt"),(91,"corrected.py","third.txt"),(92,"verify.py","first.txt"),
             (93,"verify.py","first.txt"),(94,"corrected.py","second.txt"),(95,"verify.py","first.txt"),
             (96,"direct.py","third.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(98,"adjacent.py","first.txt"),(98,"dual.py","second.txt"),(99,"verify.py","first.txt"),
             (99,"revised.py","second.txt"),(99,"parity.py","fourth.txt"),(99,"six.py","fifth.txt"),
             (99,"det6.py","sixth.txt"),(100,"verify.py","first.txt"),(101,"verify.py","first.txt"),
             (101,"adjusted.py","second.txt"),(102,"verify.py","first.txt"),(103,"verify.py","first.txt"),
             (104,"verify.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(106,"verify.py","first.txt"),(106,"exact.py","second.txt"),(107,"exact.py","first.txt"),
             (107,"tree.py","second.txt"),(108,"bounds.py","first.txt"),(109,"verify.py","first.txt"),
             (110,"verify.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(112,"verify.py","first.txt"),(113,"verify.py","first.txt"),(114,"corrected.py","second.txt"),
             (115,"verify.py","first.txt"),(115,"bounds.py","second.txt"),(116,"verify.py","first.txt"),
             (117,"verify.py","first.txt"),(118,"corrected.py","second.txt"),(119,"verify.py","first.txt"),
             (120,"verify.py","first.txt"),(120,"exact.py","second.txt"),(121,"verify.py","first.txt"),
             (122,"initial.py","fallback.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend((i,"verify.py","first.txt") for i in (123,124,125))
jobs.extend([(126,"check.py","first.txt"),(127,"check.py","first.txt"),
             (128,"charge.py","charge.txt"),(128,"probe.py","probe.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend((i,"check.py","first.txt") for i in (129,130,131,132))
jobs.extend([(133,"verify.py","first.txt"),(133,"tilt.py","second.txt"),
             (134,"probe.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend((i,"check.py","first.txt") for i in (135,136,137,138,140))
jobs.extend([(139,"final.py","third.txt"),(141,"fixed.py","second.txt"),
             (141,"rare.py","third.txt"),(142,"probe.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(143,"check.py","first.txt"),(144,"scan.py","first.txt"),(144,"local.py","local.txt"),
             (144,"fixed.py","certificate.txt"),(145,"separate.py","result.txt"),(146,"check.py","result.txt"),
             (146,"paths.py","more.txt"),(147,"check.py","result.txt"),(147,"large.py","large.txt"),
             (148,"check.py","result.txt"),(148,"small.py","small.txt"),(149,"probe.py","first.txt"),
             (149,"structured.py","structured.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(150,"check.py","first.txt"),(150,"recursive.py","explicit.txt"),
             (151,"check.py","first.txt"),(151,"chain.py","result.txt"),
             (152,"fixed.py","second.txt"),(153,"small.py","second.txt"),
             (154,"check.py","first.txt"),(154,"catalog.py","second.txt"),
             (155,"check.py","first.txt"),(156,"check.py","first.txt"),(156,"chain.py","second.txt"),
             (157,"check.py","first.txt"),(158,"check.py","first.txt"),
             (158,"line.py","second.txt"),(159,"small.py","second.txt")])
if "--recent" in sys.argv: jobs=[]
jobs.extend([(160,"solve.py","first.txt"),(160,"replay.py","more.txt"),
             (161,"check.py","first.txt"),(162,"check.py","first.txt"),
             (163,"check.py","first.txt"),(163,"family.py","family.txt"),
             (164,"saddle.py","first.txt"),(165,"holdout.py","holdout.txt"),
             (166,"check.py","first.txt"),(167,"check.py","first.txt"),
             (168,"check.py","first.txt"),(168,"game.py","game.txt"),
             (169,"check.py","first.txt"),(169,"certify.py","corners.txt"),
             (170,"adversary.py","first.txt"),(170,"curve.py","curve.txt")])
if "--recent" in sys.argv: jobs=[]
units=[53800,409930,364840,209502,1487496,117732,147404,352505,249318,59532,130000,949746,678946,670116,5000,5000]
assert sum(units)<8000000 and 16*12+sum(t*4**t for t in range(1,9))==units[13]
print("replay allowance",sum(units))
jobs.extend([(171,"check.py","first.txt"),(172,"exact.py","exact.txt"),(173,"check.py","first.txt"),
             (174,"check.py","first.txt"),(175,"holdout.py","holdout.txt"),(176,"check.py","first.txt"),
             (177,"fixed.py","second.txt"),(178,"verify.py","first.txt"),(178,"signed.py","signed.txt"),
             (179,"check.py","first.txt"),(180,"check.py","first.txt"),(180,"tight.py","second.txt"),
             (181,"check.py","first.txt"),(181,"cycle.py","second.txt"),(182,"dp.py","first.txt"),
             (182,"reverse.py","reverse.txt"),(182,"try.py","scan.txt"),(183,"solve.py","first.txt"),
             (183,"bounds.py","bounds.txt"),(184,"check.py","first.txt"),(185,"check.py","first.txt"),
             (185,"hard.py","second.txt"),(185,"menu.py","menu.txt"),(186,"holdout.py","holdout.txt")])
if "--recent" in sys.argv: jobs=[]
units=[246728,126785,275558,1145364,882000]
assert sum(units)<3000000
print("F187-191 replay allowance",sum(units))
jobs.extend([(187,"check.py","first.txt"),(187,"bounds.py","second.txt"),(188,"check.py","first.txt"),
             (189,"check.py","first.txt"),(189,"fixed.py","second.txt"),(190,"code.py","first.txt"),
             (190,"chain.py","second.txt"),(191,"holdout.py","holdout.txt")])
if "--recent" in sys.argv: jobs=[]
units=[47775,60313+25400+5305+23171+3993+2981,153784,19905]
assert sum(units)<1000000
print("F192-195 replay allowance",sum(units))
jobs.extend([(192,"solve.py","first.txt"),(192,"policy.py","policy.txt"),(192,"simple.py","simple.txt"),
             (193,"residual.py","second.txt"),(193,"triple.py","triple.txt"),(193,"more.py","more.txt"),
             (193,"waves.py","waves.txt"),(193,"schedule.py","schedule.txt"),(193,"opposite.py","opposite.txt"),
             (194,"holdout.py","holdout.txt"),(195,"game.py","first.txt"),(195,"pairs.py","pairs.txt"),
             (195,"compare.py","third.txt"),(195,"rate.py","rate.txt")])
if "--recent" in sys.argv: jobs=[]
units=[2000,400000,60000,30000,200,50000,150000,300000,50000,10000,30000,140000,800000,320000,440000,80000]
assert sum(units)<5000000
print("F196-207 replay allowance",sum(units))
jobs.extend([(196,"bound.py","first.txt"),(196,"channel.py","second.txt"),(197,"check.py","first.txt"),
 (197,"interval.py","second.txt"),(198,"fixed.py","second.txt"),(198,"small.py","small.txt"),
 (199,"build.py","first.txt"),(200,"holdout.py","holdout.txt"),(200,"offline.py","offline.txt"),
 (200,"small.py","small.txt"),(201,"probe.py","first.txt"),(202,"solve.py","first.txt"),
 (203,"check.py","first.txt"),(203,"finite.py","second.txt"),(204,"check.py","first.txt"),
 (204,"many.py","second.txt"),(205,"check.py","first.txt"),(206,"check.py","first.txt"),
 (207,"offline.py","offline.txt")])
if "--recent" in sys.argv: jobs=[]
units=[60000,65000,170000,325000,30000,200000,335000,220000]
assert sum(units)<3000000
print("F208-215 replay allowance",sum(units))
jobs.extend([(208,"first.py","first.txt"),(208,"solve.py","second.txt"),(208,"adjust.py","fourth.txt"),
 (209,"revised.py","second.txt"),(209,"law.py","third.txt"),(210,"offline.py","offline.txt"),
 (211,"check.py","first.txt"),(211,"sample.py","second.txt"),(211,"full.py","third.txt"),(211,"exact.py","fourth.txt"),
 (212,"reduced.py","second.txt"),(213,"check.py","first.txt"),(213,"waves.py","second.txt"),
 (214,"masks.py","first.txt"),(214,"five.py","third.txt"),(214,"tangent.py","fourth.txt"),
 (215,"check.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[241676,8150,239466,135966,256433,116005,180022,271833]
assert sum(units)<3000000
print("F216-223 replay allowance",sum(units))
jobs.extend([(216,"search.py","first.txt"),(216,"examples.py","second.txt"),(217,"verify.py","first.txt"),
 (218,"kernel.py","first.txt"),(218,"stop.py","second.txt"),(219,"test.py","first.txt"),
 (220,"multi.py","first.txt"),(220,"mixture.py","second.txt"),(221,"blocks.py","first.txt"),
 (221,"likelihood.py","second.txt"),(222,"code.py","first.txt"),(222,"check.py","second.txt"),
 (223,"offline.py","offline.txt")])
if "--recent" in sys.argv: jobs=[]
units=[138071,203878,27038,63837,157256]
assert sum(units)<1000000
print("F229-233 replay allowance",sum(units))
jobs.extend([(229,"revised.py","third.txt"),(229,"hard.py","second.txt"),(229,"grid.py","fourth.txt"),
 (230,"cuts.py","first.txt"),(230,"hard.py","second.txt"),(231,"enumerate.py","first.txt"),
 (231,"word.py","second.txt"),(232,"exact.py","first.txt"),(232,"coupled.py","second.txt"),
 (232,"graphs.py","third.txt"),(233,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[17668,298355,297520,244757,702797]
assert sum(units)<2000000
print("F234-238 replay allowance",sum(units))
jobs.extend([(234,"lanes.py","first.txt"),(234,"merge.py","second.txt"),(235,"small.py","first.txt"),
 (235,"profile.py","second.txt"),(235,"partition.py","third.txt"),(236,"shared.py","first.txt"),
 (236,"forced.py","second.txt"),(237,"path.py","first.txt"),(237,"gaps.py","second.txt"),
 (238,"verify.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[265208+41066,51638,280584,413475,487581,262422+38808]
assert sum(units)<2000000
print("F239-244 replay allowance",sum(units))
jobs.extend([(239,"all.py","second.txt"),(239,"blocks.py","third.txt"),(240,"states.py","first.txt"),
 (241,"stack.py","first.txt"),(242,"minima.py","first.txt"),(243,"rounds.py","first.txt"),
 (244,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[459130,275690,504610,248470,292998,147670]
assert sum(units)<2000000
print("F245-250 replay allowance",sum(units))
jobs.extend([(245,"chain.py","first.txt"),(246,"mixing.py","first.txt"),(247,"order.py","first.txt"),
 (248,"test.py","first.txt"),(248,"lower.py","second.txt"),(249,"test.py","first.txt"),
 (249,"greedy.py","second.txt"),(249,"small.py","third.txt"),(250,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[397634,28740,1800,54764,79115,44537+2*(32796+35200)+12000,275744]
assert sum(units)<1300000
print("F251-257 replay allowance",sum(units))
jobs.extend([(251,"design.py","first.txt"),(252,"randoms.py","first.txt"),(252,"slow.py","second.txt"),
 (253,"corrected.py","second.txt"),(254,"labels.py","first.txt"),(255,"audit.py","first.txt"),
 (256,"search.py","first.txt"),(256,"complete.py","fourth.txt"),(256,"emit.py","solutions.txt"),
 (256,"verify.py","check.txt"),(257,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[61189,37072,211665,313657,225238]
assert sum(units)<900000
print("F258-264 replay allowance",sum(units))
jobs.extend([(258,"grid.py","first.txt"),(258,"rows.py","second.txt"),(260,"exact.py","first.txt"),
 (260,"series.py","second.txt"),(261,"search.py","first.txt"),(263,"charge.py","first.txt"),
 (264,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[74929+25488,206161,3982,139698]
assert sum(units)<500000
print("F265-268 replay allowance",sum(units))
import tempfile
if "--recent" not in sys.argv:
 with tempfile.TemporaryDirectory() as scratch:
    src=folders[267]
    out=subprocess.check_output([sys.executable,"-B",src/"induction.py"],cwd=scratch)
    assert out==(src/"second.txt").read_bytes() and (Path(scratch)/"states.json").read_bytes()==(src/"states.json").read_bytes()
    print("matched",267,"second.txt and states.json")
jobs.extend([(265,"other.py","second.txt"),(265,"narrower.py","fourth.txt"),(266,"verify.py","first.txt"),
 (267,"walk.py","first.txt"),(267,"prefixes.py","third.txt"),(268,"checked.py","second.txt")])
if "--recent" in sys.argv: jobs=[]
units=[49689,61023,52290,100460,28222,72278,42816,249162,88561,376544,443752]
assert sum(units)<1700000
print("F269-276 replay allowance",sum(units))
jobs.extend([(269,"lower.py","first.txt"),(269,"drift.py","second.txt"),(269,"sharp.py","third.txt"),
 (270,"fixed.py","second.txt"),(270,"responses.py","third.txt"),(271,"control.py","second.txt"),
 (272,"grid.py","first.txt"),(272,"parity.py","second.txt"),(273,"quick.py","second.txt"),
 (274,"certify.py","first.txt"),(274,"arcs.py","second.txt"),(275,"count.py","first.txt"),
 (276,"test.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[245609,735129,903599,92792,245609]
assert sum(units)<2300000
print("F277-279 replay allowance",sum(units))
jobs.extend([(277,"offline.py","first.txt"),(278,"trials.py","first.txt"),(279,"verify.py","first.txt"),(279,str(folders[277]/"offline.py"),"second.txt")])
if "--recent" in sys.argv: jobs=[]
units=[130229,325376,166780,207274,245609,276506,117821,453318,224576,426305,585565]
assert sum(units)<3200000
print("F280-287 replay allowance",sum(units))
jobs.extend([(280,"test.py","first.txt"),(281,"check.py","first.txt"),(282,"test.py","first.txt"),(283,"offline.py","first.txt"),(283,str(folders[277]/"offline.py"),"second.txt"),(284,"triples.py","first.txt"),(284,"blocks.py","second.txt"),(284,"larger.py","third.txt"),(285,"direct.py","first.txt"),(286,"schedule.py","first.txt"),(287,"tighter.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[834578,144364,384365,1398209,7516,620276,515000,86875,207184,541318,114819,329142,141118,401058]
assert sum(units)<6000000
print("F288-296 replay allowance",sum(units))
jobs.extend([(288,"search.py","first.txt"),(288,"more.py","second.txt"),(288,"gil.py","third.txt"),(289,"many.py","first.txt"),(289,"fixture.py","second.txt"),(290,"search.py","first.txt"),(290,"bridge.py","second.txt"),(290,"proof.py","third.txt"),(291,"verify.py","first.txt"),(292,"compile.py","first.txt"),(293,"revised.py","second.txt"),(294,"verify.py","first.txt"),(295,"fixed.py","second.txt"),(296,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[291736,108214,527300,785313,1066794,42628,63714,419648]
assert sum(units)<3500000
print("F297-303 replay allowance",sum(units))
jobs.extend([(297,"exact.py","first.txt"),(297,"structured.py","second.txt"),(298,"check.py","first.txt"),(299,"corrected.py","second.txt"),(300,"check.py","first.txt"),(301,"check.py","first.txt"),(302,"test.py","first.txt"),(303,"revised.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[144240,467205,674192,524920,296998]
assert sum(units)<2200000
print("F304-308 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(304,309))
if "--recent" in sys.argv: jobs=[]
units=[311106,686382,2,326464,354922,155178,871052]
assert sum(units)<2800000
print("F309-314 replay allowance",sum(units))
jobs.extend([(309,"offline.py","first.txt"),(310,"offline.py","first.txt"),(310,"control.py","second.txt"),(311,"subset.py","first.txt"),(312,"offline.py","first.txt"),(313,"offline.py","first.txt"),(314,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[119164,383208,101070,303380,128382,18432,100632,89540,844362]
assert sum(units)<2200000
print("F315-322 replay allowance",sum(units))
jobs.extend([(315,"offline.py","first.txt"),(316,"offline.py","first.txt"),(317,"fixed.py","second.txt"),(318,"offline.py","first.txt"),(319,"offline.py","first.txt"),(319,"lower.py","second.txt"),(320,"offline.py","first.txt"),(321,"offline.py","first.txt"),(322,"replay.py","second.txt")])
if "--recent" in sys.argv: jobs=[]
units=[356380,218518,68348,707364,126642,81650,107781,183267,19386,407823]
assert sum(units)<2400000
print("F323-330 replay allowance",sum(units))
jobs.extend([(323,"offline.py","first.txt"),(324,"offline.py","first.txt"),(325,"offline.py","first.txt"),(326,"offline.py","first.txt"),(327,"offline.py","first.txt"),(327,"signs.py","second.txt"),(328,"offline.py","first.txt"),(329,"offline.py","first.txt"),(330,"offline.py","first.txt"),(330,"shape.py","third.txt")])
if "--recent" in sys.argv: jobs=[]
units=[413181,435000,137302,135737,186888,568228,327200,662409,114800,143656]
assert sum(units)<3200000
print("F331-338 replay allowance",sum(units))
jobs.extend([(331,"offline.py","first.txt"),(331,"rare.py","second.txt"),(332,"fixed.py","second.txt"),(332,"stress.py","third.txt"),(333,"offline.py","first.txt"),(334,"offline.py","first.txt"),(335,"bounded.py","second.txt"),(336,"offline.py","first.txt"),(337,"offline.py","first.txt"),(338,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[675262,198144,796315,108480,184290,228606,263593,208144]
assert sum(units)<2700000
print("F339-346 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(339,347))
if "--recent" in sys.argv: jobs=[]
units=[211711,393300,348534,410586,145988,518018,798936,679872]
assert sum(units)<3600000
print("F347-354 replay allowance",sum(units))
jobs.extend((i,"bounded.py","second.txt") if i in (349,350) else (i,"offline.py","first.txt") for i in range(347,355))
if "--recent" in sys.argv: jobs=[]
units=[211112,408968,59154,64464,617080,141078,312828,1115674]
assert sum(units)<3000000
print("F355-362 replay allowance",sum(units))
jobs.extend([(355,"offline.py","first.txt"),(356,"offline.py","first.txt"),(357,"bounded.py","bounded.txt"),
 (358,"offline.py","first.txt"),(359,"offline.py","first.txt"),(359,"construct.py","construct.txt"),
 (360,"offline.py","first.txt"),(360,"exact.py","exact.txt"),(361,"offline.py","first.txt"),
 (362,"offline.py","first.txt")])
if "--recent" in sys.argv: jobs=[]
units=[168324,316388,199048,55078,822878,193510,66606,323566]
assert sum(units)<3000000
print("F363-370 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(363,371))
if "--recent" in sys.argv: jobs=[]
units=[1148928,55724,487744,345076,849156,132584,985416,394656]
assert sum(units)<4500000
print("F371-378 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(371,378))
jobs.append((378,"bounded.py","bounded.txt"))
if "--recent" in sys.argv: jobs=[]
units=[563236,352634,1156464,563000,237840,73200,80088,568476]
assert sum(units)<4000000
print("F379-386 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(379,387))
if "--recent" in sys.argv: jobs=[]
units=[528088,21672,66168,546640,36156,632824,248736]
assert sum(units)<2300000
print("F387-394 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (387,388,389,390,393,394))
jobs.append((392,"corrected.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[94896,82024,59016,192720,584016,707824,170312,313220]
assert sum(units)<2300000
print("F395-402 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(396,401))
jobs.extend((i,"corrected.py","second.txt") for i in (395,401))
jobs.append((402,"bounded.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[633840,464500,14332,5874,3342,485452,273116]
assert sum(units)<2000000
print("F403-410 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (404,405,406,407,408,410))
jobs.extend([(405,"control.py","control.txt"),(409,"bounded.py","second.txt")])
if "--recent" in sys.argv: jobs=[]
units=[216752,3360,237688,685804,761304,249708,722138]
assert sum(units)<3000000
print("F411-418 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (412,414,415,416,417,418))
jobs.append((413,"corrected.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[690804,48328,40040,783000,1445668,770804,1353088]
assert sum(units)<6000000
print("F419-426 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (419,421,423,424,425,426))
jobs.append((422,"corrected.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[409241,525008,169758,1375264,500070,72050,817446]
assert sum(units)<6000000
print("F427-434 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (428,430,431,432,433))
jobs.extend([(427,"corrected.py","second.txt"),(434,"bounded.py","second.txt")])
if "--recent" in sys.argv: jobs=[]
units=[754400,587554,1154812,697120,727384,677314,212604]
assert sum(units)<6000000
print("F435-442 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (435,436,437,438,439,441,442))
jobs.append((441,"cross.py","cross.txt"))
if "--recent" in sys.argv: jobs=[]
units=[414694,928030,541370,680932,502400,487244,24]
assert sum(units)<6000000
print("F443-450 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (446,447,448,449,450))
jobs.extend([(443,"corrected.py","second.txt"),(445,"old.py","new.txt")])
if "--recent" in sys.argv: jobs=[]
units=[1385994,982656,984192,437898,1254000,102840]
assert sum(units)<7500000
print("F451-458 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (451,452,453,454,457,458))
if "--recent" in sys.argv: jobs=[]
units=[1076,434604,79232,166030,176044,143752,380732]
assert sum(units)<3000000
print("F459-466 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (459,460,461,463,464,465,466))
jobs.extend([(460,"sorted.py","sorted.txt"),(463,"trees.py","trees.txt"),(465,"ordered.py","ordered.txt")])
if "--recent" in sys.argv: jobs=[]
units=[43228,258764,50286,270906,350670,84392,163010]
assert sum(units)<3000000
print("F467-474 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (467,469,470,471,472,473))
jobs.extend([(467,"arch.py","arch.txt"),(468,"corrected.py","second.txt"),(469,"blocks.py","blocks.txt")])
if "--recent" in sys.argv: jobs=[]
units=[345538,1284690,532996,494910,403510,874246,61204,277434]
assert sum(units)<5000000
print("F475-482 replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (475,477,479,480,481,482))
jobs.extend([(476,"bounded.py","second.txt"),(478,"corrected.py","second.txt"),(479,"wrap.py","wrap.txt"),(480,"lift.py","lift.txt")])
if "--recent" in sys.argv: jobs=[]
units=[943096,1129272,71000,1051626,751176,144244,56116,400000]
assert sum(units)<5000000
print("F483-490 allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (483,484,487,488,489))
jobs.append((486,"bounded.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[133340,359816,637168,67486,470672,12258,738352,400000]
assert sum(units)<5000000
print("F491-498 allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (493,495,496,497))
jobs.extend((i,"corrected.py","second.txt") for i in (491,492,494))
if "--recent" in sys.argv: jobs=[]
units=[13148,1233694,442040,26372,856152,1334016,79144,18968]
assert sum(units)<5000000
print("F499-506 allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(499,507))
if "--recent" in sys.argv: jobs=[]
units=[770121,1132744,562944,708280,527664,235590]
assert sum(units)<5000000
print("F507-514 replayed studies allowance",sum(units))
jobs.append((507,"corrected.py","second.txt"))
jobs.extend((i,"offline.py","first.txt") for i in range(509,514))
if "--recent" in sys.argv: jobs=[]
units=[254068,495664,734752,549312,648768,774000,83728]
assert sum(units)<5000000
print("F515-522 replayed studies allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (515,518,519,522))
jobs.extend((i,"bounded.py","second.txt") for i in (516,517))
jobs.append((520,"stable.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[564480,690928,1096892,1180672,1119202,280400]
assert sum(units)<5000000
print("F523-530 replayed studies allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (523,524,525,527,528,529))
jobs.extend([(527,"scan.py","scan.txt"),(527,"search.py","search.txt")])
if "--recent" in sys.argv: jobs=[]
units=[286080,620576,619632,390680,1205762,675951,300600]
assert sum(units)<5000000
print("F531-538 replayed studies allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (531,532,533,534,535,538))
jobs.append((536,"ordered.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
# Per-pass guards in the six scripts. Ledger entries already include this replay.
units=[480768,547010,648000,299652,206360,613251]
assert sum(units)<5000000
print("F539-544 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(539,545))
if "--recent" in sys.argv: jobs=[]
units=[172064,554610,355880,401600]
assert sum(units)<5000000
print("F546-549 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(546,550))
if "--recent" in sys.argv: jobs=[]
units=[632950,573780,304260,141888,270424]
assert sum(units)<5000000
print("F551-555 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(551,556))
if "--recent" in sys.argv: jobs=[]
units=[447264,281848,681000,431568,604651]
assert sum(units)<5000000
print("F556-561 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (556,559,560,561))
jobs.append((557,"fixed.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[462000,662978,1000,653384,299168,690273]
assert sum(units)<5000000
print("F562-567 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (563,565,566,567))
jobs.extend([(564,"fixed.py","second.txt"),(564,"control.py","control.txt"),(567,"edge.py","extra.txt")])
if "--recent" in sys.argv: jobs=[]
units=[315600,735360,228641,461613]
assert sum(units)<5000000
print("F568-573 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (569,570,571,572))
if "--recent" in sys.argv: jobs=[]
units=[306000,462302,672000,321280,659600]
assert sum(units)<5000000
print("F574-578 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(574,579))
if "--recent" in sys.argv: jobs=[]
units=[390000,75720,153504,550400,494960]
assert sum(units)<5000000
print("F579-585 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (580,581,583,584,585))
jobs.append((580,"decision.py","decision.txt"))
if "--recent" in sys.argv: jobs=[]
units=[275760,600000,636900,522128,653984,220032,544078]
assert sum(units)<5000000
print("F586-592 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(586,593))
jobs.append((590,"six.py","six.txt"))
if "--recent" in sys.argv: jobs=[]
units=[677152,324708,438480,349092]
assert sum(units)<5000000
print("F593-597 one-pass replay allowance",sum(units))
jobs.extend([(594,"offline.py","first.txt"),(595,"sweeps.py","sweeps.txt"),(596,"offline.py","first.txt"),(597,"blocks.py","blocks.txt")])
if "--recent" in sys.argv: jobs=[]
units=[136100,209963,570528,670000,686566,58000]
assert sum(units)<5000000
print("F598-604 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (598,599,600,602,604))
jobs.append((601,"period.py","period.txt"))
if "--recent" in sys.argv: jobs=[]
units=[179701,340795,156495,334913,191334,272886,301188]
assert sum(units)<5000000
print("F605-611 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (605,606,607,609,610,611))
jobs.append((608,"endpoints.py","endpoints.txt"))
if "--recent" in sys.argv: jobs=[]
units=[374122,543376,500772,232400,680480]
assert sum(units)<5000000
print("F612-617 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in range(613,618))
if "--recent" in sys.argv: jobs=[]
units=[541520,248571,543606,456886,506470,113104]
assert sum(units)<5000000
print("F618-624 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (618,620,621,622,623,624))
if "--recent" in sys.argv: jobs=[]
units=[443498,503595,279870,593219]
assert sum(units)<5000000
print("F625-629 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (626,627,628,629))
if "--recent" in sys.argv: jobs=[]
units=[597766,241288,667604,667696]
assert sum(units)<5000000
print("F630-634 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (631,632,633,634))
if "--recent" in sys.argv: jobs=[]
units=[739444,543655,622041]
assert sum(units)<5000000
print("F635-638 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (635,637,638))
if "--recent" in sys.argv: jobs=[]
units=[523976,796512,219415,735987,509240,208250]
assert sum(units)<5000000
print("F639-644 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (639,640,641,642,643,644))
if "--recent" in sys.argv: jobs=[]
units=[632002,785920,4596,410170]
assert sum(units)<5000000
print("F645-647 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (645,646,647))
jobs.append((646,"verify.py","second.txt"))
if "--recent" in sys.argv: jobs=[]
units=[477037,449969,479256,552096,776680]
assert sum(units)<5000000
print("F648-653 one-pass replay allowance",sum(units))
jobs.extend((i,"offline.py","first.txt") for i in (649,650,651,652))
jobs.append((653,"fixed.py","fixed.txt"))
for i,program,expected,*args in jobs:
    if i in (522,538,546,559,560,563,564,569,574,575,580,583,594,604,613,620,626,637,649):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==491:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==475:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==465:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (457,458):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (445,446,448):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (435,441):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (421,422):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (404,405):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==397:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (392,393,394):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==378:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==370:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==361:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (348,349,353,354):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (339,341,346):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==333:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (303,308,314,322):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==296:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (283,287):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==282:os.environ["PYTHONPATH"]=str(folders[282])
    if i in (277,278,279):
        os.environ["PYTHONPATH"]=os.pathsep.join(map(str,[folders[277],folders[278]] if i!=279 or program=='verify.py' else [Path("research/foundations").resolve()]))
        os.environ["PYTHONSAFEPATH"]="1"
    if i==270: os.environ["PYTHONPATH"]=str(folders[270])
    if i==268:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i in (258,264):
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==257:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==250:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==244:
        os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
        os.environ["PYTHONSAFEPATH"]="1"
    if i==238: os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
    if i==233: os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
    if i==223: os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
    if i==195:
        os.environ["PYTHONPATH"]=str(folders[193])
    if i==196: os.environ["PYTHONPATH"]=str(Path("research/foundations").resolve())
    d=folders[i]
    out=subprocess.check_output([sys.executable,"-B",program,*args],cwd=d)
    assert out==(d/expected).read_bytes(), (d,expected)
    print("matched",i,expected,flush=True)
print("Native traces checked offline. No fresh native trial or workspace suite.")

