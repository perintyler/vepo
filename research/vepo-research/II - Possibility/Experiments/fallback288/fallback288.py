from closure287 import *
def bounds(D):
    P=sorted((t,p)for t in range(2) for p,v in D[t].items()if v and v!=D[1-t].get(p))
    failed=set()
    with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
        with patch.object(trace_model,'HERE',Path(__file__).parent):
            cc=trace_model.build_reader(Path(tmp))
        args=[]
        for i,p in enumerate(P):
            path=Path(tmp)/str(i)
            path.write_bytes(D[p[0]][p[1]])
            args.append(path)
        out=subprocess.run([cc,*args],text=True,capture_output=True,check=True)
    cuts={}
    known={'function_item','impl_item','struct_item','enum_item','trait_item','type_item','union_item','mod_item','use_declaration','const_item','static_item','foreign_mod_item','extern_crate_declaration'}
    flags=0
    for line in out.stdout.splitlines():
        tag,*row=line.split()
        if tag=='P':
            j,err=map(int,row)
            p=P[j];buf=D[p[0]][p[1]]
            flags+=err
            if err:failed.add(p[1])
            cuts[p]=[]
        elif tag=='I' and row[3]=='0' and row[2]in known:
            end=int(row[1])
            if buf[end:end+1]==b'\n':cuts[p].append(end+1)
    print("parser",len(P),flags,out.stderr.strip())
    return cuts,failed
def bins(D,cuts,failed):
    B=dict(cuts)
    for p in sorted(failed):
        for t,d in enumerate(D):
            row=B[t,p]=[]
            z=u=0
            for ln in lines(d.get(p,b'')):
                z+=len(ln)
                if any(scan(ln)):
                    u+=1
                    if u%16==0:row.append(z)
    return B
if __name__=='__main__':
    D=read(sys.argv[1])
    cuts,failed=bounds(D)
    P=sorted(set().union(*D))
    print('fallback',[i for i,p in enumerate(P)if p in failed])
    for variant,(B,F)in enumerate([(cuts,failed),(cuts,set()),(bins(D,cuts,failed),set())]):
        w=Work()
        path,blocks,clauses=compile_model(D,B,F,True,w)
        print("model",variant,len(path),Counter(map(len,clauses)),w,flush=True)
        try:
            stats,steps,val=solve(path,clauses,w)
            print("answer",val,len(steps),verify(path,clauses,steps,w),w)
            peak=max(({path[i]for i in C}for C in steps),key=len)
            print('files',sorted(peak),sorted(i for i in peak if P[i]in failed))
            print("proof",sha256(json.dumps(steps).encode()).hexdigest())
        except OverflowError as e:print("stop",e,w)
