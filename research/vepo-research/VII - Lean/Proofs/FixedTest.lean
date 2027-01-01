import FixedCriterion
import MetricCheck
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

def can (ids : Word) (B : Nat) (T : Winners.Table) (x y : Nat) :=
  decide (x<B) && decide (y<B) &&
    ids.all fun i => Width.checkTri (T i x) (some 1) (T i y)

theorem canLaw : can ids B T x y=true ↔ Allowed ids B T x y := by
  simp only [can,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true,Width.triLaw]
  simp [Allowed,and_assoc]

def provides (ids : Word) (B : Nat) (T : Winners.Table) (i j : Nat) :=
  match T i j with
  | some (d+1) => (List.range B).any fun x => decide (T i x=some d) && can ids B T x j
  | _ => true

theorem supplyLaw : provides ids B T i j=true ↔
    ∀ d, T i j=some (d+1) → ∃ x, T i x=some d ∧ Allowed ids B T x j := by
  unfold provides
  cases e : T i j with
  | none => simp
  | some d =>
    cases d with
    | zero => simp
    | succ d =>
      simp only [List.any_eq_true,List.mem_range,Bool.and_eq_true,decide_eq_true_eq,canLaw]
      simp [Allowed];grind

def check (ids : Word) (B : Nat) (T : Winners.Table) :=
  Width.valid ids B T && ids.all fun i => (List.range B).all (provides ids B T i)

theorem checkLaw : check ids B T=true ↔ ∃ E, Real ids B T E := by
  simp only [check,Bool.and_eq_true,Width.validLaw,List.all_eq_true,List.mem_range,supplyLaw]
  constructor
  · rintro ⟨v,p⟩
    exact ⟨Allowed ids B T,sufficientRule ⟨v.inside,v.self,v.zero,fun _ _ e => e,p⟩⟩
  rintro ⟨_,r⟩
  exact ⟨necessary r.1.1 r.2,(necessaryRule (maximal r).2).tight⟩

#print axioms checkLaw
end Fixed
end Geometry
end Rewire
end Envelope
