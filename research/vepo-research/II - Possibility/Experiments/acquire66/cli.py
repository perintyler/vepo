from pathlib import Path
from unittest.mock import patch
import json,sys
import acquisition
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'direct54'))
import oracle
spec=json.loads(Path(sys.argv[2]).read_bytes())
trees=dict(zip((spec[k] for k in ('old','new','target')),oracle.snapshots(sys.argv[1]),strict=True))
sys.argv=['acquisition.py',sys.argv[2],'--target','1000000000000','--extra','20','--failures','2','--answers',str(base/'acquire66/answers.json'),'--address','853298675712']
with patch.object(acquisition,'read_snapshot',trees.__getitem__):
    acquisition.main()
