import ProfileAffine
import ProfileCases
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Linear

open Example

theorem opposite :
    nonconstant [coin,other] [coin,other] ∧
    affine [coin,other] [indicator coin] ∧
    ¬∃ fs, decodes [coin,other] fs ∧ fs.length≤1 := by
  have d : coin≠other := by
    intro e
    have b : other true := e ▸ (show coin true from rfl)
    contradiction
  have a : coin≠truth Bool := fun e => (show ¬coin false by decide)
    (e.symm ▸ (show truth Bool false from trivial))
  have b : other≠truth Bool := fun e => (show ¬other true by decide)
    (e.symm ▸ (show truth Bool true from trivial))
  have h : live coin := ⟨true,rfl⟩
  have g : live other := ⟨false,rfl⟩
  have r : reps [coin,other] [coin,other] := by
    refine ⟨by simp [d],fun t => ?_⟩
    exact ⟨fun m => ⟨m,by simp at m;rcases m with rfl|rfl <;> assumption⟩,And.left⟩
  refine ⟨⟨r.1,?_⟩,?_,by rw [width minimaAlone.1 r];decide⟩
  · intro t
    refine ⟨fun m => ⟨m,?_⟩,And.left⟩
    simp at m
    rcases m with rfl|rfl <;> constructor <;> assumption
  intro t m
  simp at m
  rcases m with rfl|rfl
  · exact .feature (by simp)
  have e : indicator other=(fun i => (1:Rat)+(-1)*indicator coin i) := by
    funext i
    cases i <;> simp [indicator,coin,other,Rat.add_zero,Rat.add_neg_cancel]
  rw [e]
  exact .add (.feature (by simp)) (.scale _ (.feature (by simp)))

abbrev u : Mask Bool := fun _ => True

theorem dependent :
    reps [coin,other,u] [coin,other,u] ∧
    decodes [coin,other,u] [indicator coin,indicator other] := by
  have h := opposite.1
  have a : coin≠u := ((h.2 coin).mp (by simp)).2.2
  have b : other≠u := ((h.2 other).mp (by simp)).2.2
  have d : coin≠other := by simpa using h.1
  refine ⟨⟨by simp [a,b,d],?_⟩,?_⟩
  · intro t
    refine ⟨fun m => ⟨m,?_⟩,And.left⟩
    simp at m
    rcases m with rfl|rfl|rfl
    · exact ⟨true,rfl⟩
    · exact ⟨false,rfl⟩
    exact ⟨true,trivial⟩
  intro t m
  simp at m
  rcases m with rfl|rfl|rfl
  · exact .feature (by simp)
  · exact .feature (by simp)
  have e : indicator u=(fun i => indicator coin i+indicator other i) := by
    funext i
    cases i <;> simp [indicator,u,coin,other,Rat.add_zero,Rat.zero_add]
  rw [e]
  exact .add (.feature (by simp)) (.feature (by simp))

#print axioms opposite
#print axioms dependent
end Linear
end Profiles
end Shared
