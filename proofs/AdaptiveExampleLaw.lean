import AdaptiveExample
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

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

namespace Five

def bits (n : Nat) : Bits := fun i => n.testBit i

theorem cover (h : All (energy (target cs.length) (file cs [])) D) (n i j k : Nat)
    (b : (change (bits n) i j k).eval amount≠0) : i∈D ∨ j∈D ∨ k∈D := by
  apply Classical.byContradiction
  intro q
  simp only [not_or] at q
  have u := specializeTest (h (bits n)).1 q.1 q.2.1 q.2.2
  simp only [change,mixed,amountLaw] at b u
  omega

theorem lower (h : All (energy (target cs.length) (file cs [])) D) :
    3≤D.length := by
  have h012 := cover h 0 0 1 2 (by decide)
  have h013 := cover h 0 0 1 3 (by decide)
  have h014 := cover h 4 0 1 4 (by decide)
  have h023 := cover h 0 0 2 3 (by decide)
  have h024 := cover h 2 0 2 4 (by decide)
  have h034 := cover h 2 0 3 4 (by decide)
  have h123 := cover h 1 1 2 3 (by decide)
  have h124 := cover h 1 1 2 4 (by decide)
  have h134 := cover h 0 1 3 4 (by decide)
  have h234 := cover h 1 2 3 4 (by decide)
  match D with
  | [] => simp at h012
  | [i] => simp only [List.mem_singleton] at *;omega
  | [i,j] => simp only [List.mem_cons,List.not_mem_nil,or_false] at *;omega
  | _::_::_::_ => simp

theorem sharp : Exact (energy (target cs.length) (file cs [])) 2 3 := by
  have h : Within (energy (target cs.length) (file cs [])) [0,1,2] 2 :=
    (withinLaw ..).mpr ⟨plan,by simp [allowed,plan],run,by decide⟩
  refine ⟨⟨_,h,exponential h⟩,?_,fun _ => lower⟩
  intro us n m
  obtain ⟨D,_,_,b,q⟩ := exponential m
  have := lower q
  by_cases e : n≤1
  · have := Nat.pow_le_pow_right (n:=2) (by decide) e;omega
  omega

theorem layout :
    (target cs.length).length=8 ∧ (labels (file cs [])).length=5 ∧
    ∀ x, (render (file cs []) x).length=20 := by
  refine ⟨by decide,by decide,fun x => ?_⟩
  rw [Alternating.fixed,show count x []=0 by rfl]
  decide

#print axioms sharp
end Five
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
