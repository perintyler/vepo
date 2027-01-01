import QuotientLaw
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}
variable {A C : Winners.Table}

theorem agree (a : Real ids B T E) (b : Real ids B U E) :
    Edits.Agree ids (List.range B) T U := by
  rintro ⟨i,j⟩ ⟨p,m⟩
  have l : j<B := List.mem_range.mp m
  change T i j=U i j
  cases e : T i j with
  | some d => exact ((b.2 _ p _ l _).mpr ((a.2 _ p _ l _).mp e)).symm
  | none =>
    cases t : U i j with
    | none => rfl
    | some d =>
      have := (a.2 _ p _ l _).mpr ((b.2 _ p _ l _).mp t)
      simp [this] at e

theorem reflect (a : Real ids B T E) (s : Edits.Agree ids (List.range B) T U) :
    Real ids B U E := by
  refine ⟨a.1,?_⟩
  intro i p j l d
  have e : T i j=U i j := s (i,j) ⟨p,List.mem_range.mpr l⟩
  rw [← e]
  exact a.2 _ p _ l _

theorem congruent (s : Insert ids B bD T U)
    (a : Edits.Agree ids (List.range B) T A) (b : Edits.Agree ids (List.range B) U C) :
    Insert ids B bD A C := by
  obtain ⟨v,x,y,E,⟨h,t,e⟩,g⟩ := s
  exact ⟨Edits.trans (Edits.symm (Edits.sameAgree a)) (Edits.trans v (Edits.sameAgree b)),
    x,y,E,⟨reflect h a,reflect t b,e⟩,g⟩

theorem invariant (s : Link ids B bD T U) : Edits.Same ids (List.range B) T U := by
  induction s with
  | stay a b => exact Edits.sameAgree (agree a.1 b.1)
  | move t => exact t.1
  | back _ h => exact Edits.symm h
  | join _ _ h g => exact Edits.trans h g

def feasible (ids : Word) (B : Nat) (bD : Bool) (T : Winners.Table) :=
  if bD then accepts ids B T else Fixed.check ids B T

theorem feasibleLaw : feasible ids B bD T=true ↔ ∃ E, State ids B bD T E := by
  cases bD <;> simp [feasible,acceptsLaw,checkLaw,State,Eligible,Mode]

#print axioms invariant
#print axioms congruent
#print axioms feasibleLaw
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
