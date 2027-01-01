import PairwiseTest
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def generated (t : Word) (ss : List Site) := tables (ss.map Site.i) (energy t ss)

theorem sameCost (h : exactTest t ss=true) : price (generated t ss)=energy t ss :=
  compiled (energySupport t ss) ((representation (energySupport t ss)).mp (testLaw.mp h))

def network (t : Word) (ss : List Site) :=
  if exactTest t ss then prepare (generated t ss) else none

theorem switchTest :
    (network t ss).isSome=true ↔ Pairwise (energy t ss) ∧ Switchable (energy t ss) := by
  unfold network
  split
  · rename_i p
    rw [Option.isSome_iff_ne_none,ne_eq,reject,sameCost p,Classical.not_not]
    simp [testLaw.mp p]
  rename_i p
  simp [← testLaw,p]

theorem networkLaw {s : Bits} {g : Net} (p : network t ss=some (s,g)) (x h : Bits) :
    CutModel.value g x h=energy t ss (flipBits s x) := by
  unfold network at p
  split at p
  · rename_i e
    rw [prepared p,sameCost e]
  contradiction

def search (t : Word) (ss : List Site) (D : SetList) :=
  if exactTest t ss then optimize (generated t ss) D else none

theorem result {D : SetList} (p : search t ss D=some x) : Best (energy t ss) x := by
  unfold search at p
  split at p
  · rename_i e
    rw [← sameCost e]
    exact optimum p
  contradiction

theorem possible (D : SetList) :
    (search t ss D).isSome=true ↔ Pairwise (energy t ss) ∧
      ∀ v, Switchable (residual (energy t ss) D v) := by
  unfold search
  split
  · rename_i p
    rw [Option.isSome_iff_ne_none,ne_eq,failure,Classical.not_not]
    simp only [testLaw.mp p,true_and]
    simp only [← sameCost p,pinLaw,forall_const]
  rename_i p
  simp [← testLaw,p]

theorem bestPins (h : exactTest t ss=true) :
    ∃ D x, Minimum (signs (generated t ss)) D ∧ search t ss D=some x ∧ Best (energy t ss) x := by
  obtain ⟨D,x,m,a,b⟩ := optimalPins (generated t ss)
  rw [sameCost h] at b
  exact ⟨D,x,m,by simp [search,h,a],b⟩

#print axioms switchTest
#print axioms possible
#print axioms bestPins
end PairwiseCost
end Residual
end Alignment
end CutModel
