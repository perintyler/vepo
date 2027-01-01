from submit import *
import ast
targets=dict(P=['Proc','descendants','ancestors','TreeTracker'],Q=['validate','load'],R=['parse_trace_file_with_stats'],B=['judge'])
def get(c):
 f=files[c]+'.py'
 s=(base/'base'/f).read_text()
 t=ast.parse(s)
 included=[]
 for x in t.body:
    if isinstance(x,(ast.Import,ast.ImportFrom)) or getattr(x,'name','') in targets[c] or (c=='B' and x==t.body[0]) or (c=='P' and isinstance(x,ast.Assign) and any(getattr(a,'id','') in ['Match','QUIET_WINDOW_S','QUIET_CPU_FRACTION']for a in x.targets)):
        included.append(''.join(s.splitlines(True)[min([x.lineno]+[a.lineno for a in getattr(x,'decorator_list',[])])-1:x.end_lineno]))
 return f+'\n'+'\n'.join(included)
for k,(team,letters)in names.items():
 lines=(base/'SPEC').read_text().splitlines()
 packet=[lines[0]]+[l for l in lines if l[:1] and l[0]in letters and l[1]==' ']
 packet+=['These are exact relevant excerpts from your modules. All omitted code remains in place.']
 packet+=[get(c) for c in letters]
 (base/'packets'/k).write_text('\n\n'.join(packet))
