from pathlib import Path
import sys
p=Path(sys.argv[1])/'crates/vepo-direct/src/source.rs'
s=p.read_text()
needle='    if gix::objs::compute_hash(oid.kind(), obj.kind, &obj.data) != oid {'
assert s.count(needle)==1
p.write_text(s.replace(needle,'    eprintln!("ACQUIRE {} {:?} {}", oid, obj.kind, obj.data.len());\n'+needle))
