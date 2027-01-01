from pathlib import Path
import subprocess,json,sys,os
root=Path(sys.argv[1])
exe=sys.argv[2]
env={k:v for k,v in os.environ.items() if not k.startswith(('VEPO_','GIT_'))}
env.update(HOME=str(root),GIT_CONFIG_NOSYSTEM='1')
def call(*a):return json.loads(subprocess.check_output([exe,'-C',root,*a,'--json'],cwd=root,env=env))
assert not (root/'hold').exists()
for i in range(16):
    pin=call('op','log','--ref',f'fork{i}','-l','1')[0]['new_delta_id']
    assert call('read',pin,'case.go')==dict(delta_id=pin,path='case.go',executable=False,content='package p\nvar q'+chr(65+i)*(1+i)+' int\n')
    print(i,pin,'OK')
