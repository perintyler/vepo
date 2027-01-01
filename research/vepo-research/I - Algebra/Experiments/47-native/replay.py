"""Compile unchanged in-memory graph methods from both exact saved files.

Replaces only provider and ID wrappers. No new workspace dependencies.
"""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from git_replay import git,TIP

folder=Path(__file__).resolve().parent

def implementation(name,src):
    s=(folder/src).read_text()
    return 'mod '+name+' {\n'+'''use std::collections::{HashMap,VecDeque};
type DeltaId=usize;
type StoreError=();
''' + s[s.index('#[derive(Default)]'):s.index('impl VepoStore')] + s[s.index('impl Ancestry {'):s.index('#[cfg(test)]')] + '''
pub fn replay(g:&[Vec<usize>], ids:&[usize])->((Vec<usize>,Option<usize>,Option<usize>),usize){
    let mut calls=0;
    let graph=Ancestry::load(ids.iter(),|&i|{ calls+=1; Ok(g[i].clone()) }).unwrap();
    let heads=graph.maximal().map(|(i,_)|ids[i]).collect();
    let plan=graph.planner_base();
    ((heads,plan,graph.repair_base(plan.as_ref())),calls)
}
}
'''

driver='''
fn main(){
    let g:Vec<Vec<usize>>=std::io::stdin().lines().map(|s|
        s.unwrap().split_whitespace().map(|i|i.parse().unwrap()).collect()
    ).collect();
    for order in 0..3 {
        let mut adj=g.clone();
        for row in &mut adj {
            match order {1=>row.reverse(),2=>row.sort(),_=>{}}
        }
        for (a,b) in [(1,1),(7,3),(257,1),(3,7),(1,257)]{
            let (mut n,mut original,mut new,mut gain)=(0,0,0,0);
            for parents in &adj {
                if let &[x,y]=parents.as_slice() {
                    let mut input=vec![x;a];
                    input.extend(vec![y;b]);
                    let (old,l)=baseline::replay(&adj,&input);
                    let (updated,r)=candidate::replay(&adj,&input);
                    assert_eq!(old,updated);
                    assert!(r<=l);
                    n+=1;
                    original+=l;
                    new+=r;
                    gain+=usize::from(r<l);
                }
            }
            println!("{order} {a} {b} {n} {original} {new} {gain}");
        }
    }
}
'''
raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
labels={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
graph=''.join(' '.join(str(labels[x]) for x in row[1:])+'\n' for row in sorted(raw))
assert len(raw)==469
source=implementation('baseline','original.rs')+implementation('candidate','ancestry.rs')+driver
with TemporaryDirectory(prefix='algebra-native-') as d:
    exe=Path(d)/'in-memory'
    subprocess.run(['rustc','--edition','2021','--crate-name','paired','-','-o',str(exe)],
                   text=True,input=source,check=True)
    subprocess.run([str(exe)],text=True,input=graph,check=True)
