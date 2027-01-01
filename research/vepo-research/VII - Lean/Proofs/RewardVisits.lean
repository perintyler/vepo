import RewardLeaves
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

namespace Rewards
open Adaptive
variable {ls : SetList} {c : Int}

def reachableLeaves : Plan → SetList → Bits → Nat
  | .leaf, _, _ => 1
  | .ask i l r, D, v =>
    if i∈D then (if v i then reachableLeaves r D v else reachableLeaves l D v)
    else reachableLeaves l (i::D) (setAt v i false)+reachableLeaves r (i::D) (setAt v i true)

theorem atMost (p : Plan) (D : SetList) (v : Bits) :
    reachableLeaves p D v ≤ leaves p := by
  induction p generalizing D v with
  | leaf => exact Nat.le_refl _
  | ask i l r a b =>
    rw [reachableLeaves,leaves]
    split
    · split <;> have := a D v <;> have := b D v <;> omega
    exact Nat.add_le_add (a _ _) (b _ _)

theorem trimmed (d : es.flatten.Nodup) (i : Nat) (b : Bool) :
    i∉(trim i b es).flatten := by
  induction es with
  | nil => simp [trim]
  | cons e es ih =>
    rw [List.flatten_cons,List.nodup_append] at d
    by_cases m : i∈e
    · cases b <;> simp [trim,m,d.1.not_mem_erase,ih d.2.1]
    simp [trim,m,ih d.2.1]

theorem visits {p : Plan} (d : es.flatten.Nodup) (h : Valid (priceOf c es) p)
    (q : ∀ i∈D, i∉es.flatten) (v : Bits) :
    weight es≤reachableLeaves p D v := by
  induction p generalizing c es D v with
  | leaf => rw [atLeaf d h];exact Nat.le_refl _
  | ask i l r a b =>
    rw [Valid,trimLaw d,trimLaw d] at h
    rw [reachableLeaves]
    split
    · rename_i m
      rw [(untouched (q i m) false).1,(untouched (q i m) true).1] at h
      split
      · exact b d h.2 q _
      exact a d h.1 q _
    have e (t : Bool) : ∀ j∈i::D, j∉(trim i t es).flatten := by
      intro j l
      rcases List.mem_cons.mp l with rfl|u
      · exact trimmed d _ _
      exact fun m => q j u ((residualGroups ..).subset m)
    exact Nat.le_trans (division d i).1 (Nat.add_le_add
      (a ((residualGroups ..).nodup d) h.1 (e false) _)
      (b ((residualGroups ..).nodup d) h.2 (e true) _))

theorem leafBudget (d : es.flatten.Nodup) :
    (∃ p, allowed us p ∧ Valid (energy (goal es) (sites es)) p ∧
      reachableLeaves p [] base≤n) ↔ Cover es us ∧ weight es≤n := by
  constructor
  · rintro ⟨p,m,h,b⟩
    refine ⟨coverLaw.mp (exhaustion h m),?_⟩
    rw [transfer] at h
    exact Nat.le_trans (visits d h (by simp) _) b
  rintro ⟨h,b⟩
  obtain ⟨p,m,u,e⟩ := optimal d h (bias (layout es))
  exact ⟨p,m,by rw [transfer];exact u,Nat.le_trans (atMost ..) (by omega)⟩

#print axioms leafBudget
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
