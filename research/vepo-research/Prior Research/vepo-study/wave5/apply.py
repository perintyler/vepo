"""Run a local author's transformation once then bind the outputs to their own Delta."""
from submit import *
k=sys.argv[1]
d=base/'code'/k
def edit(filename, old, new):
 p=d/filename
 assert filename in paths(names[k][1])
 s=p.read_text()
 assert s.count(old)==1,old
 p.write_text(s.replace(old,new,1))
def test(c,text):
 assert c in names[k][1]
 (d/('test_evidence_'+c+'.py')).write_text(text)
exec(compile(sys.stdin.read(),'<local-edit>','exec'))
submit(k)
