import sys,json
from pathlib import Path
from source import fetch
import migration
base=Path(__file__).resolve().parent.parent
cache=[(json.loads((base/f/'sources.json').read_bytes()),r) for f,r in zip(('obligations11','search14'),sys.argv[1:3],strict=True)]
def read(pin):
    for index,folder in cache:
        if pin in index:return fetch(index,folder,pin)
    raise KeyError(pin)
migration.read_snapshot=read
migration.main(["--all","--check",str(Path(__file__).with_name("migration_plans.json"))])
