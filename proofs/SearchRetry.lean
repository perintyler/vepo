import SearchAdaptive
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

open Envelope.Retry

theorem necessary {t : Tree (Grid ds) Bool (Grid ds)} (h : solves ds t k) :
    ∀ y∈batch ds, ∃ x, y∈trace (answer ds x) t := by
  let qs := (states ds).flatMap (fun x => trace (answer ds x) t)
  have r : recovers ds qs := by
    intro x z a
    have b : readout (answer ds x) t=readout (answer ds z) t := by
      apply stable
      intro y m
      have f := a y (List.mem_flatMap.mpr ⟨x,allStates x,m⟩)
      exact Bool.eq_iff_iff.mpr ((answerLaw _ _).trans (f.trans (answerLaw _ _).symm))
    exact (h x).1.symm.trans (b.trans (h z).1)
  intro y m
  obtain ⟨x,_,p⟩ := List.mem_flatMap.mp ((forced _).mp r m)
  exact ⟨x,p⟩

def robust (ds : List Nat) (e k : Nat) :=
  ∃ t, ∀ x, Robust (answer ds x) x t e k

theorem eraseLaw (ds : List Nat) (e k : Nat) :
    robust ds e k ↔ ∃ t, solves ds t (k-e) := by
  constructor
  · rintro ⟨t,p⟩
    exact ⟨burn e t,fun x => first (p x)⟩
  rintro ⟨t,p⟩
  refine ⟨repeatAsk (origin ds) k t,fun x => ?_⟩
  have a := retry (origin ds) t (answer ds x) k e (p x).2
  rw [(p x).1] at a
  exact a

theorem adaptiveErasures (bs : List Nat) (e k : Nat) :
    robust (shape bs) e k ↔ bs.sum=0 ∨ bs.sum+e≤k := by
  rw [eraseLaw,adaptive]
  omega

theorem repeated (n b : Nat) : shape (List.replicate n b)=List.replicate n (2^b-1) := by
  simp [shape]

theorem literalBudget (i b e k : Nat) :
    robust (literal i b) e k ↔ 2*i*b=0 ∨ 2*i*b+e≤k := by
  unfold literal
  rw [← repeated,adaptiveErasures,List.sum_replicate_nat]

#print axioms necessary
#print axioms adaptiveErasures
#print axioms literalBudget
end Search
end Comparator
