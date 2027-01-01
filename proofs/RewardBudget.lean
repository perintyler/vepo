import RewardReady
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

def Cover (es : Graph) (D : SetList) := ∀ e∈es, SupportGap.Few e D

theorem onesLaw : Good es D ones ↔ Cover es D :=
  ⟨fun h e m => h e m (fun _ _ _ => rfl),fun h e m _ => h e m⟩

theorem coverLaw : All (energy (goal es) (sites es)) D ↔ Cover es D := by
  simp only [All,fileLaw]
  exact ⟨fun p => onesLaw.mp (p ones),fun a _ e m _ => a e m⟩

theorem sameBudget :
    Adaptive.Within (energy (goal es) (sites es)) us n ↔ Fixed (energy (goal es) (sites es)) us n := by
  refine ⟨fun h => ?_,fixedWithin⟩
  obtain ⟨p,m,u,b⟩ := (withinLaw ..).mp h
  obtain ⟨w,r,d⟩ := routeLaw u m ones
  exact clean w (coverLaw.mpr (onesLaw.mp (fileLaw.mp d))) (Nat.le_trans r b)

theorem attain :
    Adaptive.Within (energy (goal es) (sites es)) us n ↔
      ∃ D, D⊆us ∧ D.Nodup ∧ D.length≤n ∧ Cover es D := by
  rw [sameBudget,Fixed]
  simp only [coverLaw]

theorem chooseValues :
    (∃ v, Ready (residual (energy (goal es) (sites es)) D v)) ↔
      ∀ e∈es, ¬SupportGap.Few e [] → ∃ i∈e, i∈D := by
  simp only [fileLaw]
  constructor
  · rintro ⟨v,h⟩ e m b
    apply Classical.byContradiction
    intro q
    obtain ⟨i,j,u⟩ := h e m (fun k r p => (q ⟨k,r,p⟩).elim)
    apply b
    refine ⟨i,j,fun k r => ?_⟩
    have := u r
    have z : k∉D := fun d => q ⟨k,r,d⟩
    simpa [z] using this
  intro h
  refine ⟨base,fun e m b => ?_⟩
  by_cases q : SupportGap.Few e []
  · obtain ⟨i,j,u⟩ := q
    refine ⟨i,j,fun k r => ?_⟩
    have := u r
    simp at this
    simp;grind
  obtain ⟨i,r,d⟩ := h e m q
  have := b i r d
  contradiction

#print axioms sameBudget
#print axioms chooseValues
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
