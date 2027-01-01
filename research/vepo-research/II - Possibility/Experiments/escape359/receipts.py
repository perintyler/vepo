from pathlib import Path
from hashlib import sha256
for study in ['syntax355','scope356','hard357','anchor358']:
    root=Path(__file__).parent.parent/study
    def check(receipt):
        for row in receipt:
            digest,path=row.split('  ')
            assert '/'not in path and sha256((root/path).read_bytes()).hexdigest()==digest
    lines=(root/'FREEZE').read_text().splitlines()
    check(lines[1:])
    check((root/'EVIDENCE.sha256').read_text().splitlines())
    assert (root/'REPORT.md').read_text().splitlines()[-1].startswith('Evidence async')
    print(study,*lines)
