"""Standalone Mac parser and stdio checks using the pinned local debug binary and an empty cwd."""
import sys, os, json, subprocess as sp, tempfile, pathlib, array, fcntl, termios, time, select, resource, hashlib
binary=pathlib.Path(sys.argv[1]).resolve()
print('Mac CLI',binary.name,'SHA256',hashlib.sha256(binary.read_bytes()).hexdigest())
print('Stack limits in bytes',resource.getrlimit(resource.RLIMIT_STACK))
def encode(req):
    return (json.dumps(dict(jsonrpc='2.0',**req))+'\n').encode()
with tempfile.TemporaryDirectory(dir=binary.parents[2]) as cwd:
    kw=dict(cwd=cwd,env=dict(HOME=cwd,PATH='/usr/bin:/bin',VEPO_DATA_DIR=cwd,TMPDIR=cwd))
    def run(args,data=b''):
        p=sp.run([binary,*args],input=data,capture_output=True,timeout=20,**kw)
        print('argv',args,'rc',p.returncode,'stderr',p.stderr[:160].decode().replace(cwd,'SCRATCH'))
        return p
    for args in [['--help'],['live','--help'],['run','--help']]:
        assert run(args).returncode==0
    for args in [['run','saved','--virtual','--no-capture','--','/usr/bin/true'],['live','--jobs','2']]:
        p=run(args)
        assert p.returncode==1
    p=run(['run','saved','--virtual','--writable-deps','--no-capture','--','/usr/bin/true'])
    assert p.returncode==2 and b'cannot be used' in p.stderr
    # No repository or command execution required by list, ping and parse errors.
    p=run(['mcp'],encode(dict(id=1,method='tools/list'))+encode(dict(id=2,method='tools/list',params={'cursor':'30'})))
    first,second=[json.loads(line)['result'] for line in p.stdout.splitlines()]
    print('tool counts',len(first['tools']),len(second['tools']),'cursor',first['nextCursor'],'last',second['tools'][0]['name'])
    assert len(first['tools'])==30 and first['nextCursor']=='30' and second['tools'][0]['name']=='vepo_live'
    ping=encode(dict(id=3,method='ping'))
    p=run(['mcp'],b'{"id":4,"method":"ping","params":{"x":1,"x":2}}\n'+ping)
    duplicate,following=map(json.loads,p.stdout.splitlines())
    print('duplicate field',duplicate['error'],'next ping id',following['id'])
    assert duplicate['error']['code']==-32700 and following['id']==3
    for extra in [0,1]:
        body=b' '*(16*1024*1024-len(ping)+extra)+ping
        p=run(['mcp'],body+ping)
        print('frame bytes',len(body),'response count',len(p.stdout.splitlines()))
        assert (p.returncode,len(p.stdout.splitlines()))==((1,0) if extra else (0,2))
    # Observe unread stdin with an extra read fd. No calls requiring a Vepo store.
    readfd,writefd=os.pipe()
    def available(fd):
        n=array.array('i',[0]);fcntl.ioctl(fd,termios.FIONREAD,n,True);return n[0]
    p=sp.Popen([binary,'mcp'],stdin=readfd,stdout=sp.PIPE,stderr=sp.PIPE,**kw)
    try:
        with os.fdopen(writefd,'wb',buffering=0) as feed:
            for i in range(10):
                feed.write(encode(dict(method='tools/list',id=i)))
            assert select.select([p.stdout],[],[],10)[0]
            time.sleep(.3)
            before=available(readfd)
            cancel=encode(dict(method='notifications/cancelled',params={'requestId':99}))
            feed.write(cancel)
            time.sleep(.3)
            after=available(readfd)
            print('Open stdout paused, pending stdout bytes',available(p.stdout),'pending stdin bytes before',before,'after',after,'cancellation frame bytes',len(cancel))
            assert after-before==len(cancel)
        data,err=p.communicate(timeout=10)
        print('After drain replies',len(data.splitlines()),'unread stdin',available(readfd),'exit',p.returncode)
        assert len(data.splitlines())==10 and not available(readfd) and p.returncode==0
    finally:
        os.close(readfd)
        if p.poll() is None:
            p.kill()
            p.wait()
