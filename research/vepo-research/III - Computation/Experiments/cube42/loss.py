from pathlib import Path
exec(Path("cube.py").read_text().split("print(sys.version)")[0])
left=80000
for d,groups in [(1,[(0,),(1,)]),(2,[(0,1),(2,),(3,)]),(3,[(0,),(1,),(2,3),(4,5),(6,7)]),(3,[(0,),(1,),(2,),(3,),(4,5,6,7)])]:
    test('stress'+str(d),d,groups,F(1,2))
print(80000-left)
