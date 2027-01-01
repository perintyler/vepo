"""Private review manifest. Zero-based IDs are identical to JSON."""
from pathlib import Path
import json,csv,sys
def labels(groups):return {p:i for i,g in enumerate(groups) for p in g}
def build(out):
    def read(k):return json.loads((out/(k+'.json')).read_text())
    r=read('candidate')
    f=read('refined')['plans']
    inputs=read('main-inputs')
    table=labels(r['groups'])
    wave=labels(f['6']['waves'])
    united=labels(f['12']['waves'])
    with (out/'assignment.csv').open('w',newline='') as file:
        w=csv.writer(file)
        w.writerow(['review_id','read_position','wave_hypothesis','joint_alternative','effort','mode_before','mode_after','path'])
        for p in sorted(table,key=lambda p:(table[p],p)):
            assert p in wave or p in r['gate']
            w.writerow(['R%02d'%table[p],r['reading'].index(table[p])+1 if p in wave else 'gate',
                        'W%d'%wave[p] if p in wave else 'gate','J%02d'%united[p] if p in united else 'gate',
                        inputs['effort'][p],*inputs['files'][p][:2],p])
if __name__=='__main__':build(Path(sys.argv[1]))
