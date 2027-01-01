import json,pathlib,sys,tempfile,subprocess as sp,hashlib
def ping(id):
    return (json.dumps(dict(jsonrpc='2.0',method='ping',id=id))+'\n').encode()
with tempfile.TemporaryDirectory() as cwd:
    kw=dict(cwd=cwd,env=dict(HOME=cwd,PATH='/usr/bin:/bin',VEPO_DATA_DIR=cwd,TMPDIR=cwd))
    lists=[]
    for item in sys.argv[1:]:
        binary=pathlib.Path(item).resolve()
        print('SHA-256',hashlib.sha256(binary.read_bytes()).hexdigest())
        inp=b'{"id":1,"method":"tools/list"}\n{"id":2,"method":"ping","params":{"x":1,"x":2}}\n'+b' '*(16777217-len(ping(3)))+ping(3)+ping(4)
        p=sp.run([binary,'mcp'],input=inp,capture_output=True,timeout=20,**kw)
        result=[json.loads(line) for line in p.stdout.splitlines()]
        print('exit',p.returncode,'stderr',p.stderr.decode().strip(),'replies',result[1:])
        lists.append([x['name'] for x in result[0]['result']['tools']])
        print('first page',len(lists[-1]),'cursor',result[0]['result'].get('nextCursor'))
    assert lists[0]==lists[1]
    print('Equal tool names and order',lists[0])
