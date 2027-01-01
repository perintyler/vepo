import CountDeterminant
import GuardedHistory
namespace Envelope
namespace Batch
open Counts Guarded Winners
variable {w s xs ys : Word} {cs : Rules} {c : Clause} {p : Rule Nat} {k m : Nat}

def mass (s : Word) (p : Rule Nat) :=
  p.demand + (s.map fun x => (p.coeff x).natAbs).sum

def size (s : Word) (cs : Rules) :=
  1 + (cs.map fun c => mass s c.rule).sum

theorem term {i : Nat} (e : i ∈ xs) : i ≤ xs.sum := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    rw [List.sum_cons]
    rcases List.mem_cons.mp e with rfl|e
    · omega
    have := ih e
    omega

theorem bound (t : c ∈ cs) : Short.Small s (size s cs) c.rule := by
  have a : mass s c.rule ≤ (cs.map fun c => mass s c.rule).sum :=
    term (List.mem_map.mpr ⟨c,t,rfl⟩)
  unfold mass at a
  unfold size mass
  refine ⟨by omega, fun x e => ?_⟩
  have b : (c.rule.coeff x).natAbs ≤ (s.map fun z => (c.rule.coeff z).natAbs).sum :=
    term (List.mem_map.mpr ⟨x,e,rfl⟩)
  omega

def clauses (cs : Rules) : Formula Nat :=
  cs.map fun c => [Winners.hit c.guard,c.rule]

theorem interprets : Models s ys (clauses cs) ↔ Admits cs (expand s ys) := by
  simp [Models,clauses,Admits,← meetsLaw]
  <;> simp [meetsLaw,hitLaw]

theorem fits : Short.Cap s (size s cs) (clauses cs) := by
  intro z e p t
  obtain ⟨c,h,rfl⟩ := List.mem_map.mp e
  simp only [List.mem_cons,List.not_mem_nil,or_false] at t
  rcases t with rfl|rfl
  · refine ⟨by simp [size,Winners.hit], fun x _ => ?_⟩
    simp only [Winners.hit,size]
    split <;> simp
  exact bound h

theorem short (e : w ⊆ s) (a : Admits cs w) :
    ∃ v : Word, v ⊆ s ∧ Admits cs v ∧ v.length ≤ Exterior.Packing.cap s.length (size s cs) := by
  obtain ⟨ys,y⟩ := encode e
  obtain ⟨zs,t,l,b⟩ := Exterior.Packing.formula
    (interprets.mpr (reorder cs y.symm a)) fits (by simp [size])
  exact ⟨_,sub,interprets.mp t,by rw [Brief.count l];exact b⟩

#print axioms short
end Batch
end Envelope
