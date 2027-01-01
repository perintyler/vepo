import AdaptiveShape
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

namespace Sharp
variable {g : Energy} {k j' : Nat} {p : Plan} {c : Int}

theorem evenBill (p : Plan) (k : Nat) (x : Bits) :
    2*(bill p k x/2)=bill p k x := by
  induction p generalizing k with
  | leaf => simp [bill]
  | ask i l r a b =>
    specialize a (k+1)
    specialize b (k+1+size l)
    simp only [bill,surcharge]
    split <;> split <;> omega

def half (p : Plan) : Energy := fun x => bill p 0 x/2

theorem supports (p : Plan) : Supported (List.range (3*size p)) (half p) := by
  intro x y h
  have e : bill p 0 x=bill p 0 y := localBill _ _ (fun i _ m =>
    h i (List.mem_range.mpr (by omega)))
  rw [half,half,e]

theorem oneFile (p : Plan) :
    ∃ t ss, Exact (energy t ss) (depth p) (size p) := by
  let vs := List.range (3*size p)
  let cs := clauses vs (half p)
  have w : energy (target cs.length) (file cs []) =
      (fun x => costShift vs (half p)+bill p 0 x) := by
    funext x
    exact (Alternating.universal (supports p) x).trans
      (congrArg (costShift vs (half p)+·) (evenBill p 0 x))
  exact ⟨_,_,w.symm ▸ exactBill p 0 (constant (costShift vs (half p)))⟩

theorem spectrum (d n : Nat) :
    (∃ t ss, Exact (energy t ss) d n) ↔ d≤n ∧ n<2^d := by
  constructor
  · rintro ⟨_,_,e⟩
    exact limits e
  rintro ⟨a,b⟩
  obtain ⟨p,rfl,rfl⟩ := shape d n a b
  exact oneFile p

#print axioms spectrum
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
