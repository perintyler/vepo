import subprocess,sys,pathlib
folder=pathlib.Path(__file__).resolve().parent
def bv(x,n):return f'(_ bv{x} {n})'
def run(a,b,n,name):
    commands=['(set-logic QF_BV)','(set-option :sat.max_conflicts 12000)']
    def var(s,k):
        commands.append(f'(declare-fun {s} () (_ BitVec {k}))')
        return s
    def req(q):commands.append('(assert '+q+')')
    final={}
    for plan,text in enumerate([a,b]):
        active=[]
        for i in range(n):
            bit=var(f'g{plan}_{i}',4)
            value=var(f't{plan}_{i}',1)
            req(f'(bvule {bit} {bv(8,4)})')
            active.append([f'(or (= {bit} {bv(8,4)}) '+ ' '.join(f'(= {bit} {bv(2*k+((x>>k)%2),4)})' for k in range(4))+')' for x in range(16)])
        for x in range(16):
            p=bv(1,n+1)
            for i in range(n):
                val=f't{plan}_{i}'
                z=f'p{plan}_{x}_{i}'
                commands.append(f'(define-fun {z} () (_ BitVec {n+1}) (ite {active[i][x]} (concat ((_ extract {n-1} 0) {p}) {val}) {p}))')
                p=z
            final[plan,x]=p
        req(f'(= {p} {bv(int("1"+text.replace("a","0").replace("b","1"),2),n+1)})')
    for x in range(15):
        req(f'(= {final[0,x]} {final[1,x]})')
    commands.extend(['(check-sat)','(get-info :reason-unknown)','(get-value ('+' '.join(f'{k}{j}_{i}' for j in range(2) for i in range(n) for k in 'gt')+'))'])
    file=folder/(name+'.smt2')
    file.write_text('\n'.join(commands))
    try:
        s=subprocess.run(['z3','-st',str(file)],capture_output=True,text=True,timeout=6)
        (folder/(name+'.txt')).write_text(s.stdout+s.stderr)
        print(name,s.returncode,s.stdout[:150],s.stderr[:150])
    except subprocess.TimeoutExpired:
        print(name,'timeout')
if __name__=='__main__':
    run('abbaaab','baaabba',14,'fixed')
