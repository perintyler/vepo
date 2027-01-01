from pathlib import Path
import sys,json
from source import fetch
import trace_model
index=json.loads(Path(__file__).resolve().parent.parent.joinpath("obligations11/sources.json").read_bytes())
trace_model.read_snapshot=lambda ref:fetch(index,sys.argv[1],ref)
from reuse_curve import main
main()
