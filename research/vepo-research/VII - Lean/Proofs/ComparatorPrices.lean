import ComparatorFixed
namespace Comparator
open Shared Shared.Profiles Shared.Profiles.Linear Shared.Profiles.Rect
variable {m : Nat} {ds : List Nat}

theorem affinePrice {X : Type} [Nonempty X] {ts : List (Mask X)}
    (a : truth X∈ts) (p : principal ts) (h : reps ts ts) (k : Nat) :
    (∃ fs, affine ts fs ∧ fs.length≤k) ↔ ts.length-1≤k := by
  classical
  have q : principal (truth X::ts) := by
    have f (t) (m : t∈truth X::ts) : t∈ts := (List.mem_cons.mp m).elim (fun e => e.symm ▸ a) id
    intro t m g
    obtain ⟨x,y,z⟩ := p t (f t m) g
    exact ⟨x,y,fun u i v => z u (f u i) v⟩
  have r : nonconstant ts (ts.erase (truth X)) := by
    refine ⟨h.1.erase _,?_⟩
    intro t
    by_cases e : t=truth X
    · subst t
      simp [h.1.not_mem_erase]
    rw [List.mem_erase_of_ne e]
    exact ⟨fun m => ⟨m,((h.2 t).mp m).2,e⟩,And.left⟩
  rw [affineWidth q r,List.length_erase_of_mem a]

theorem linearPrice (ds : List Nat) (k : Nat) :
    (∃ fs, decodes (allTests ds) fs ∧ fs.length≤k) ↔ volume ds≤k := by
  obtain ⟨r,p,l⟩ := exactTests ds
  rw [width p r,l]

theorem freeConstant (ds : List Nat) (k : Nat) :
    (∃ fs, affine (allTests ds) fs ∧ fs.length≤k) ↔ volume ds-1≤k := by
  have : Nonempty (Grid ds) := ⟨origin ds⟩
  obtain ⟨r,p,l⟩ := exactTests ds
  rw [affinePrice (good ds).1 p r,l]

theorem uniform (n m : Nat) : volume (List.replicate n m)=(m+1)^n := by
  induction n with
  | zero => simp [volume]
  | succ n ih => rw [List.replicate_succ,volume,ih,Nat.pow_succ,Nat.mul_comm]

def literal (k b : Nat) := List.replicate (2*k) (2^b-1)

theorem levels (b : Nat) : 2^b-1+1=2^b :=
  Nat.sub_add_cancel (Nat.pow_pos (by decide))

theorem prices (k b l : Nat) :
    ((states (literal k b)).length=(2^b)^(2*k)) ∧
    ((∃ fs, decodes (allTests (literal k b)) fs ∧ fs.length≤l) ↔ (2^b)^(2*k)≤l) ∧
    ((∃ fs, affine (allTests (literal k b)) fs ∧ fs.length≤l) ↔ (2^b)^(2*k)-1≤l) ∧
    ((∃ bs, recovers (literal k b) bs ∧ bs.length≤l) ↔ 2*k*(2^b-1)≤l) := by
  rw [(count _).2,linearPrice,freeConstant,optimum]
  simp [literal,uniform,levels,List.sum_replicate_nat]

#print axioms prices
end Comparator
