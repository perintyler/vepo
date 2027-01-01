import RefinedCriterion
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

namespace Anonymous
variable {D : Nat} {mult : X → Nat}

variable {fine : I → List Y} {erase : Y → X}

variable [DecidableEq X]

def admits (is : List I) (obs : I → List X) :=
  ∃ (Y : Type) (fine : I → List Y) (erase : Y → X), Refines is obs fine erase

theorem diagonal (xs : List X) (x : X) (h : x∈xs) (n : Nat) :
    (List.replicate n x)∈draws xs n ∧
    weight (fun z => xs.count z) (List.replicate n x)=(xs.count x)^n := by
  constructor
  · apply Powers.drawn.mpr
    refine ⟨List.length_replicate,?_⟩
    intro y m
    rw [(List.mem_replicate.mp m).2];exact h
  induction n with
  | zero => simp [weight]
  | succ n ih =>
    rw [Nat.pow_succ,Nat.mul_comm,List.replicate_succ,← ih]
    rfl

theorem admitsLaw (is : List I) (obs : I → List X) (n : Nat) :
    admits is (Powers.words obs n) ↔ n=0 ∨ admits is obs := by
  constructor
  · rintro ⟨Y,fine,f,p⟩
    by_cases u : n=0
    · exact Or.inl u
    right
    apply (refinesIff is obs).mpr
    let seen := fun x => ∃ i∈is, x∈obs i
    refine ⟨fun x => if h : seen x then (obs h.choose).count x else 0,?_⟩
    intro i m x a
    have h : seen x := ⟨i,m,a⟩
    simp only [dite_eq_left h]
    obtain ⟨r,e⟩ := diagonal _ x h.choose_spec.2 n
    obtain ⟨s,b⟩ := diagonal _ x a n
    apply (Nat.pow_left_inj u).mp
    rw [← e,← b]
    exact (consistentDraws (xs:=obs h.choose) (mult:=fun z => (obs h.choose).count z)
      (fun _ _ => rfl) n _ r).trans ((agrees p h.choose_spec.1 m r s).trans
      (consistentDraws (xs:=obs i) (mult:=fun z => (obs i).count z)
        (fun _ _ => rfl) n _ s).symm)
  rintro (rfl|⟨_,_,_,p⟩)
  · exact ⟨_,Powers.words obs 0,id,fun _ _ => by simp [Powers.words,draws],
      fun _ _ _ => rfl,fun _ _ _ _ _ _ => Iff.rfl⟩
  exact ⟨_,_,_,pulled p n⟩

#print axioms admitsLaw
end Anonymous
end Seed
end Hall
end Occupancy
