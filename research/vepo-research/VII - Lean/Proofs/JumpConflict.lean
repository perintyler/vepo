import JumpTest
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
variable {r : Request} {p : Nat → Bool}

def arcLoss : Request :=
  ⟨[0],5,fun _ j => [0,1,2,3,3][j]?,fun _ j => [0,1,1,2,3][j]?,[(0,2)]⟩

theorem obstruction :
    Valid arcLoss ∧
    (∃ E, Real [0] 5 arcLoss.old E ∧ DAG E) ∧
    (∃ E, Real [0] 5 arcLoss.new E ∧ DAG E) ∧
    (∀ j<5, ∀ d, arcLoss.old 0 j=some d → ∃ k, arcLoss.new 0 j=some k ∧ k≤d) ∧
    ¬∃ E, Pair arcLoss E := by
  rw [← validLaw,← acceptsLaw,← acceptsLaw,← possibleLaw]
  refine ⟨by decide,by decide,by decide,?_,by decide⟩
  intro j l
  have h : j=0 ∨ j=1 ∨ j=2 ∨ j=3 ∨ j=4 := by omega
  rcases h with rfl|rfl|rfl|rfl|rfl <;> simp [arcLoss] <;> omega

#print axioms obstruction
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
