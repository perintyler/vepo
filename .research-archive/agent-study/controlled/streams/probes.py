"""Frozen behavior probe library. Compare fingerprints on pristine and candidate trees."""
import json,os,sys,signal,time,hashlib
from pathlib import Path
NAMES=['empty','singleton','uneven','options','constructed','first','prefix','callbacks']
class Limit(BaseException):pass
def alarm(*_):raise Limit()
class Stream:
 def __init__(self,log,items,name):
  self.log=log;self.it=iter(items);self.name=name
 def __iter__(self):return self
 def __next__(self):
  v=next(self.it)
  self.log.append([self.name,v])
  return v
def run(name,fn,profile,index):
 log=[];calls=[]
 vals={'empty':[], 'singleton':[0], 'uneven':[0,3,0,2,1,0,0], 'callbacks':[0,0,4,0,2,6,0,0]}.get(profile,list(range(11)))
 a=Stream(log,vals,'a');b=Stream(log,[7,8,9],'b')
 def cb(*vs):
  calls.append(list(vs))
  return not vs[0] if len(vs)==1 else vs[0]-vs[1]
 def call():
  if name=='chunked':return fn(a,[3,0,2,None][index],strict=index==2)
  if name=='intersperse':return fn(99,a,[2,0,3,1][index])
  if name=='repeat_each':return fn(a,[3,0,1,-1][index])
  if name=='difference':return fn(a,cb,initial=[None,10,0,None][index])
  if name=='adjacent':return fn(cb,a,distance=[2,-1,0,3][index])
  if name=='interleave':return fn(*[(a,b),(a,),(),(b,a)][index])
  if name=='padded':return fn(a,5,n=[4,0,3,None][index],next_multiple=index in (0,2))
  if name=='strip':return fn(a,cb)
  raise KeyError(name)
 result=[];stage='create'
 try:
  seq=call()
  if profile=='constructed':return [log,calls]
  stage='iterate';it=iter(seq)
  for i in range({'first':1,'prefix':4}.get(profile,50)):
   stage=f'next{i}'
   try:v=next(it)
   except StopIteration:break
   result.append(v)
  if profile=='callbacks':return calls
  if profile in ('first','prefix'):return [result,log,calls]
  return result
 except Exception as exc:
  return ['exception',stage,type(exc).__name__,result]
def main(name):
 sys.path.insert(0,str(Path.cwd()))
 import more_itertools
 signal.signal(signal.SIGALRM,alarm)
 answer={}
 for profile in NAMES:
  try:
   signal.setitimer(signal.ITIMER_REAL,.25)
   results=[run(name,getattr(more_itertools,name),profile,i) for i in (range(1,4) if profile=='options' else [0])]
   text=json.dumps(results,separators=(',',':'))
   answer[profile]=hashlib.sha256(text.encode()).hexdigest()
  except (Exception,Limit):answer[profile]=None
  finally:signal.setitimer(signal.ITIMER_REAL,0)
 print(json.dumps(answer))
if __name__=='__main__':main(sys.argv[1])
