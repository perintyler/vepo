def attempt(path,clauses,limits,domains,H,k,save=None):
    smt,names,steps=encode(path,clauses,limits,domains,H,k)
    exe=shutil.which("z3")
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
    p=subprocess.Popen([exe,'-in'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    p.stdin.write(smt)
    p.stdin.flush()
    flag=p.stdout.readline().strip()
    query='(get-value ('+' '.join(names)+'))\n'if flag=='sat'and names else '(get-info :reason-unknown)\n'if flag=='unknown'else ''
    data,err=p.communicate(query)
    print("query",H,k,len(smt),sha256(smt.encode()).hexdigest(),flag,flush=True)
    if save is not None:
        save.with_suffix('.smt2').write_text(smt+query)
        save.with_suffix('.out').write_text(flag+'\n'+data+err)
    if flag=='unknown':print("reason",data.strip())
    assert flag in ['sat','unsat','unknown'] and not err and p.returncode==0,(flag,data[:300],err[:300])
    if flag!='sat':return flag,None
    model={v:x=='true'for v,x in re.findall(r'\((\w+) (true|false)\)',data)}
    assert set(model)==set(names)
    Q=steps(model)
    w=Work()
    val=verify(path,clauses,Q,w)
    assert max(val)<=k
    for j in range(H+1):
        on=set(v for row in Q[:j]for v in row)
        assert all(any((abs(x)in on)==(x>0)for x in c)for c in clauses)
    times=Counter(p for C in Q for p in set(path[v]for v in C))
    assert all(n==limits[p]for p,n in times.items())
    assert sum(map(len,Q))==len(path)
    print('witness',sum(times.values()),val,w)
    if save is not None:save.with_suffix('.json').write_text(json.dumps(Q))
    return flag,Q

