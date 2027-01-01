from git_line_plan import check,packets,Counter
small=[
    [(0,b''),(2,b'a\nb\n'),(4,b'a\nc\nb\n'),(5,b'a\nb\n')],
    [(0,b'a\nb\n'),(3,b''),(4,b'a\nb\n')],
    [(8,b'a\nb\nc\n'),(9,b'a\nc\n'),(10,b'ac')],
    [(11,b'')],
    [(1,b'0\n1\n2\n3\n4\n5\n6\n7\n8\n9\n'),
     (4,b'0\n1\n2\n3\n4\n5\n6\n7\n8\nx\n'),
     (5,b'x\n1\n2\n3\n4\n5\n6\n7\n8\nx\n')]]
total=Counter()
for v in small:
    calls=packets(v,3,set(),Counter())
    rank={j:-j if v==small[-1] else j for j,_ in v}
    check(v,calls,rank,total)
print(dict(total))
