import AdaptiveExampleLaw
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

abbrev Eight := Quad × Quad

local instance : DecidableEq Eight := @instDecidableEqProd Quad Quad inferInstance inferInstance

def tick (t : Word) (i j k : Nat) (d : Site) (b : Bool) (w : Eight) : Eight :=
  (sync t i j d (if d.i=k then true else b) w.1,
   sync t i j d (if d.i=k then false else b) w.2)

def start (t : Word) : Eight := (init t,init t)

theorem tickLaw (t : Word) (ss : List Site) (i j k : Nat) (x : Bits) :
    fold (tick t i j k) (start t) ss x =
    (fold (sync t i j) (init t) ss (setAt x k true),
     fold (sync t i j) (init t) ss (setAt x k false)) := by
  induction ss with
  | nil => rfl
  | cons d ss ih => rw [fold,ih];rfl

def third (f : Energy) (i j k : Nat) := marginal (mixed f i j) k

def values (t : Word) (ss : List Site) (i j k : Nat) :=
  ((outputs (tick t i j k) (start t) ss).map (fun w => evaluate w.1-evaluate w.2)).eraseDups

theorem valuesLaw {a : Int} :
    a∈values t ss i j k ↔ ∃ x, third (energy t ss) i j k x=a := by
  rw [values,List.mem_eraseDups,List.mem_map]
  constructor
  · rintro ⟨w,h,rfl⟩
    obtain ⟨x,rfl⟩ := (outputsLaw ..).mp h
    refine ⟨x,?_⟩
    simp only [tickLaw,syncLaw,readout,third,marginal]
  rintro ⟨x,rfl⟩
  refine ⟨_,(outputsLaw ..).mpr ⟨x,rfl⟩,?_⟩
  simp only [tickLaw,syncLaw,readout,third,marginal]

theorem profile (t : Word) (ss : List Site) (i j : Nat) (x : Bits) :
    fold (sync t i j) (init t) ss x∈four t.length := by
  rw [syncLaw]
  exact pairIn (fits _ _) (pairIn (fits _ _) (pairIn (fits _ _) (fits _ _)))

theorem bound (t : Word) (ss : List Site) (i j k : Nat) (us : List Nat) :
    (run (tick t i j k) (start t) us ss).length ≤ 2^(8*t.length+(live us ss).length) := by
  have h := boundStates (tick t i j k) (start t) us ss (grid (four t.length) (four t.length))
    (fun x => by rw [tickLaw];exact pairIn (profile ..) (profile ..))
  rw [sizeGrid,fourSize,← Nat.pow_add,← Nat.pow_add] at h
  exact Nat.le_trans h (Nat.pow_le_pow_right (by decide) (by omega))

#print axioms valuesLaw
#print axioms bound
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
