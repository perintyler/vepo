import json
from git_line_order import load
from measure import measure as menu
from measure_wire import measure as wire

if not __debug__:
    raise RuntimeError('assertions required')
ids,_,regular,opaque,source=load()
print(json.dumps(dict(tip=ids[-1],serial_paths=len(opaque),acquisition=source)))
print(json.dumps(menu(regular)),flush=True)
print(json.dumps(wire(regular)),flush=True)
