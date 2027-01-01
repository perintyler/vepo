"""Cross-check raw and joint using the independent witness criterion."""
from historybranchcompact_controls import execute
from historybranchaugment_output_control import inputs,generated,literal_eval
from historybranchcorpus_raw_control import support


def run(where,build=False):
    rows=execute(where,generated("[false,true].map fun b => (check b ts).toNat"))
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        assert literal_eval(row)==[support(n,d,a,b) for b in (False,True)]
    print(len(rows),"raw and joint checks")
