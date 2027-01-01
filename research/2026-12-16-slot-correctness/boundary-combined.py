from first import SlotCorrectness, BASE, file
from pathlib import Path
import os,sys,unittest
class Boundary(SlotCorrectness):
    def test_late(self):
        self.vepo("new", "alpha")
        self.vepo("new", "beta")
        self.vepo("edit", "alpha", "src/task.txt", "--stdin", data=b"work\n")
        p=self.create("alpha")
        print("A:",p, (p/"src/task.txt").read_bytes())
        self.release("alpha")
        print("released path:",(p/"src/task.txt").read_bytes())
        (p/"src/task.txt").write_bytes(b"late-A\n")
        (p/"src/other.txt").write_bytes(b"late-other\n")
        b=self.create("beta")
        print("same path:", b==p, "B:", (b/"src/task.txt").read_bytes(), (b/"src/other.txt").read_bytes())
        print("A stored:", self.vepo("read","alpha","src/task.txt").stdout)
        print("B stored:", self.vepo("read","beta","src/other.txt").stdout)
        print("recovery files:", [str(k.relative_to(self.home)) for k in self.home.rglob(".recovery-*")])
        self.assert_tree(b, BASE)
    def test_once(self):
        self.vepo("new","alpha")
        script="""import os
from pathlib import Path
p=Path("src/task.txt")
s=p.stat()
p.write_bytes(b"edit\\n")
os.utime(p,ns=(s.st_atime_ns,s.st_mtime_ns))
assert p.stat().st_size==s.st_size and p.stat().st_mtime_ns==s.st_mtime_ns and p.read_bytes()==b"edit\\n"
"""
        result=self.vepo("run","alpha","--",sys.executable,"-B","-I","-c",script)
        print(result.stderr)
        self.assertEqual(self.vepo("read","alpha","src/task.txt").stdout,b"edit\n")
        self.assert_verified("alpha",{**BASE,"src/task.txt":file(b"edit\n")})
Boundary.binary=Path("combined/target/release/vepo").resolve()
unittest.main(argv=[sys.argv[0],"-v","Boundary.test_late","Boundary.test_once"])
