source common.sh
remote "python3 -IB -" <<'PY'
from pathlib import Path
import re
s=Path("evidence/gates.log").read_text()
for line in s.splitlines():
    if re.search(r'(?i)(?:token|authorization|credential|password|secret)[^\w\n]{1,10}[\w-]{12,}',line):
        print("[sensitive line omitted]")
    else:print(line)
PY
