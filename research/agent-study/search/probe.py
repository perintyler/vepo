import hashlib
import json
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

lab = Path(__file__).resolve().parent
src = Path("crates/vepo-cli/src/review/contract.rs").read_text()
types = src[src.index("pub struct ActualTests") :].split("}", 1)[0] + "}"
body = src[src.index("pub fn is_setup") : src.index("pub fn bounded_redacted")]
code = (
    types
    + """
fn strip_ansi(s:&str)->&str{s}
"""
    + body
    + (lab / "held.rs").read_text()
    + """
fn main(){
 let a=ActualTests{passed:vec!["needed".into()],failed:vec![],skipped:vec![],total_executed:1,parser:"cargo_test".into()};
 let diag="No such file or directory (os error 2)";
 assert_eq!(classify_row_status(0,"b","b",false,false,false,&["needed".into()],&a,"test needed ... ok",diag),"passed");
 println!("test diagnostic ... ok");
 if std::env::args().nth(1).unwrap()!="screen" {
 held();
 assert_eq!(classify_row_status(101,"b","b",false,false,false,&[],&a,"",diag),"failed");
 println!("test held ... ok");
 }
}
"""
)
with tempfile.TemporaryDirectory() as d:
    exe = d + "/test"
    t = time.monotonic()
    p = sp.run(["rustc", "--edition=2021", "-", "-o", exe], input=code, text=True)
    build = time.monotonic() - t
    if p.returncode:
        sys.exit(2)
    t = time.monotonic()
    p = sp.run([exe, sys.argv[1]])
    print(
        json.dumps(
            dict(
                build=build,
                test=time.monotonic() - t,
                source=hashlib.sha256(code.encode()).hexdigest(),
            )
        )
    )
    if p.returncode == 101:
        print("LAB_ASSERT")
    sys.exit({0: 0, 101: 1}.get(p.returncode, 2))
