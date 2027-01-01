import DualSmall
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}
open Exterior.Packing
variable {k : Nat}

def Brief (xs : List α) (ps : System α) (k : Nat) (ys : List Nat) :=
  ys.length=ps.length ∧ support ys ≤ xs.length+1 ∧
  ∀ z ∈ ys, z ≤ (sqCap xs.length k).sqrt

theorem short (a : Magnitude xs ps k) (l : 1≤k) (t : Solves ps ys (dual xs)) :
    ∃ zs, Solves ps zs (dual xs) ∧ Brief xs ps k zs := by
  obtain ⟨us,b,g,vs,f⟩ := reduce t
  obtain ⟨p,qs,y,ts,e,r,o,v⟩ := positive (shape.mp f).1
  have h (x) (m : x ∈ xs) : 0 ≤ dot (column x) (p::qs) (y::ts) := by
    rw [← v]
    exact (shape.mp f).2 x m
  have A : Magnitude xs (p::qs) k := fun _ z => a _ (b.subset (e.mem_iff.mpr z))
  obtain ⟨ws,w,u,z⟩ := compress A l r o h
  obtain ⟨cs,c,q⟩ := transfer e.symm u
  have len := e.length_eq
  rw [List.length_cons] at len
  simp only [dual,List.length_cons,List.length_map] at g
  have n : cs.length=us.length := by rw [← c.length_eq,u,len]
  obtain ⟨ds,j,s,_,i,d⟩ := insertZeros b n
  refine ⟨ds,fun p m => ?_,j,?_,fun x f => ?_⟩
  · rw [Holds,d,← q]
    exact w p m
  · rw [s]
    exact Nat.le_trans (List.length_filter_le ..) (by omega)
  rcases i x f with rfl|t
  · exact Nat.zero_le _
  exact Nat.le_trans (z x (c.mem_iff.mpr t)) (sqMono (by omega) l)

theorem alternative (a : Magnitude xs ps k) (l : 1≤k) :
    (¬∃ zs, Solves xs zs ps) ↔ ∃ ys, Solves ps ys (dual xs) ∧ Brief xs ps k ys := by
  rw [← farkas]
  exact ⟨fun ⟨_,h⟩ => short a l h,fun ⟨ys,h,_⟩ => ⟨ys,h⟩⟩

#print axioms alternative
end Dual
end Counts
