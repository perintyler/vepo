import EmitNodes
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

open Attached Routed Ballot Conformance
variable {v : Word} {r : Test}

structure Packet where
  rows : List (Nat × Word)
  inputs : Word
  target : Nat
  deriving Repr

def edges (p : Packet) : Edges :=
  p.rows.flatMap fun row => row.2.map (row.1,·)

def write (ids : Word) (T s a : Nat) (v : Word) (c : Nat) : Packet :=
  let k := cap T s
  let E := grow (stage ids T s a) (k+k) v
  ⟨(nodes ids T s a v).eraseDups.map (fun i => (i,E.parents i)),tips (k+k) v,c⟩

theorem printed : Prints (grow (stage ids T s a) (cap T s+cap T s) v)
    (edges (write ids T s a v c)) := by
  intro x y
  simp only [edges,write,List.mem_flatMap,List.mem_map,List.mem_eraseDups,nodeLaw,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨i,t,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t,m⟩
  exact fun t => ⟨_,⟨x,t.1,rfl⟩,y,t.2,rfl,rfl⟩

theorem distinct : ((write ids T s a v c).rows.map Prod.fst).Nodup := by
  simp only [write,List.map_map,Function.comp_def]
  change (List.map id (nodes ids T s a v).eraseDups).Nodup
  rw [List.map_id]
  exact Arms.distinct _

def render (ids : Word) (T : Nat) (r : Test) :=
  let a := r.word.headD 0
  let w := r.word.tail
  let s := cutoff r.limit w
  write ids T s a (Routed.batch T s (twiceTail a w)) r.label

theorem size : (render ids T r).rows.length ≤
    2*(2*cutoff r.limit r.word.tail+2+ids.length)+2*(r.word.tail.length+1) := by
  unfold render
  simp only [write,List.length_map]
  apply Nat.le_trans (MaxKey.dedupSub _).length_le
  apply Nat.le_trans nodeCount
  simp only [Routed.batch,test,List.length_cons,List.length_map,twiceTail,List.length_append]
  omega

#print axioms printed
#print axioms distinct
#print axioms size
end EmitGraph
end Envelope
