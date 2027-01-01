"""Probe the native MCP transport directly, without starting a model."""
import json,subprocess
from pathlib import Path

def call(tool,arguments,env):
    messages=[
        dict(id=1,method='initialize',params=dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='vepo-research-check',version='1'))),
        dict(method='notifications/initialized'),
        dict(id=2,method='tools/call',params=dict(name=tool,arguments=arguments))]
    data=''.join(json.dumps(dict(jsonrpc='2.0',**m))+'\n' for m in messages)
    result=subprocess.run([env['VEPO_BIN'],'mcp'],input=data,text=True,capture_output=True,timeout=45,env=env,check=True)
    replies={x['id']:x for x in map(json.loads,result.stdout.splitlines()) if 'id' in x}
    reply=replies[2]
    if 'error' in reply or reply['result'].get('isError'):
        raise RuntimeError('MCP probe failed for '+tool+' '+str(reply)[:300])
    return json.loads(reply['result']['content'][0]['text'])

def verify(ref,expected,env):
    path='vepo.toml'
    cli=json.loads(subprocess.check_output(['vepo','read',ref,path,'--json'],env=env))
    mcp=call('vepo_read',dict(delta=ref,path=path),env)
    if cli['delta_id']!=expected or mcp.get('delta_id')!=expected or mcp.get('content')!=cli['content']:
        raise RuntimeError('CLI and MCP read parity failed: '+str(list(mcp)))
    events=[json.loads(line) for p in (Path(env['VEPO_DATA_DIR'])/'events').glob('*.jsonl') for line in p.read_text().splitlines()]
    a=[e['build'] for e in events if e.get('command')=='read' and e.get('outcome')=='ok']
    b=[e['build'] for e in events if e.get('tool')=='vepo_read' and e.get('outcome')=='ok']
    if not a or not b or a[-1]!=b[-1]: raise RuntimeError('Missing or inconsistent CLI and MCP events')
    return a[-1]
