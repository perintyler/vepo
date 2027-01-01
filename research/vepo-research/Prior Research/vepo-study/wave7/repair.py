from improve import *
source='scripts/queue_report.py'
tests='scripts/test_queue_bench.py'
targets={source:['load'],tests:['QueueReportTests']}
changes=[
[source, '    labels = CASES[row["case"]]', '''    required = {"case", "selected", "runs", "ok", "total", "checks", "select_s", "wall_s", "labels", "method"}
    if not isinstance(row, dict) or not required.issubset(row):
        raise ValueError("incomplete observation")
    if not isinstance(row["case"], str) or row["case"] not in CASES:
        raise ValueError("unknown case")
    if not isinstance(row["runs"], (list, tuple)):
        raise ValueError("invalid runs")
    labels = CASES[row["case"]]'''],
[source,'        r["set"] != "".join','''        not isinstance(r, dict)
        or not isinstance(r.get("set"), str)
        or r["set"] != "".join'''],
[source,'type(r["pass"])','type(r.get("pass"))'],
[source,'_finite_number(r["seconds"])','_finite_number(r.get("seconds"))'],
[source,'chosen != row["accepted"]','("accepted" not in row or chosen != row["accepted"])'],
[source,'if load_record.get("noisy")','if not isinstance(load_record, dict) or load_record.get("noisy")'],
[source,'if "trial" not in r:', 'if not isinstance(r, dict) or "trial" not in r:'],
[tests,'    def test_typed_fields(self):','''    def test_missing_required_fields(self):
        for key in clean_row():
            with self.subTest(key=key):
                row = clean_row()
                del row[key]
                with self.assertRaises(ValueError):
                    report.validate(row)
        for key in ("set", "pass", "seconds"):
            with self.subTest(key=key):
                row = clean_row()
                del row["runs"][0][key]
                with self.assertRaises(ValueError):
                    report.validate(row)

    def test_invalid_runs(self):
        for runs in (None, 2, [None, None], [{"set": 0}, {}]):
            with self.subTest(runs=runs), self.assertRaises(ValueError):
                report.validate(dict(clean_row(), runs=runs))

    def test_typed_fields(self):'''],
[tests,r'''            (path / "runs.jsonl").write_text(json.dumps(clean_row()) + "\n")
            with self.assertRaisesRegex(ValueError, "trial"):
                report.load(path)''',r'''            for item in (clean_row(), None, 5, False, [], "trial"):
                (path / "runs.jsonl").write_text(json.dumps(item) + "\n")
                with self.subTest(item=item), self.assertRaisesRegex(ValueError, "trial"):
                    report.load(path)''']]
changes.extend([
[source, '        validate(r)\n        key = r["case"], r["method"]', '''        validate(r)
        if r["method"] not in METHODS:
            raise ValueError("unknown ledger method")
        if r["method"] in ("queue", "rescue") and not {"accepted", "strict_exit"}.issubset(r):
            raise ValueError("missing queue metadata")
        key = r["case"], r["method"]'''],
[tests, '    def test_load_requires_trial_on_every_row(self):', '''    def test_load_requires_queue_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "load.json").write_text(json.dumps({"noisy": False}))
            for method, missing in (("queue", "strict_exit"), ("rescue", "strict_exit"),
                                    ("rescue", "accepted"), ([], None)):
                row = dict(clean_row(), trial=0, method=method, strict_exit=0)
                if missing:
                    del row[missing]
                (path / "runs.jsonl").write_text(json.dumps(row))
                with self.subTest(method=method, missing=missing):
                    with self.assertRaisesRegex(ValueError, "metadata" if missing else "method"):
                        report.load(path)

    def test_load_requires_trial_on_every_row(self):''']])
def execute():
    revision=(root/'maintenance.id').read_text().strip()
    packet=editor.packet(revision,targets)
    plan=editor.prepare(packet,changes)
    tag='three.psur2dmR-wave7-ledger-final'
    cli('fork',revision,tag)
    print(editor.apply(tag,packet,changes))
    pin=json.loads(cli('op','log','--ref',tag,'-l','1','--json'))[0]['new_delta_id']
    (base/'repair').mkdir(exist_ok=True)
    for change in plan:
        f=change['path']
        content=editor.read(pin,f)
        assert content==change['content']
        (base/'repair'/Path(f).name).write_text(content)
    write(base/'repair.json',dict(packet=packet,pin=pin,requests=changes))
    (root/'ledger.id').write_text(pin+'\n')
if __name__=='__main__':execute()
