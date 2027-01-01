import RestoreFraction
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def cost (is : List I) (obs : I → List X) (key : X → K) :=
  Anonymous.common (is.flatMap (fun i => (obs i).map (fun x =>
    reduced (block key (obs i) (key x)).length ((obs i).count x))))

omit [DecidableEq X] in
theorem blockPos (key : X → K) (m : x∈xs) : 0<(block key xs (key x)).length :=
  List.length_pos_of_mem (List.mem_filter.mpr ⟨m,by simp⟩)

theorem costPos (is : List I) (obs : I → List X) (key : X → K) :
    0<cost is obs key := by
  apply Anonymous.positive
  intro j m
  obtain ⟨i,_,r⟩ := List.mem_flatMap.mp m
  obtain ⟨x,h,rfl⟩ := List.mem_map.mp r
  have p := blockPos key h
  exact Nat.div_pos (Nat.gcd_le_left _ p) (Nat.gcd_pos_of_pos_left _ p)

theorem costLaw (q : 0<D) : reconstruct is obs key D ↔
    proportional is obs key ∧ cost is obs key ∣ D := by
  rw [law q,cost,lcmLaw]
  apply and_congr_right
  intro _
  constructor
  · intro p _ m
    obtain ⟨i,h,r⟩ := List.mem_flatMap.mp m
    obtain ⟨x,t,rfl⟩ := List.mem_map.mp r
    exact (reducedLaw (blockPos key t) _ _).mpr (p _ h _ t)
  intro p i m x h
  exact (reducedLaw (blockPos key h) _ _).mp (p _
    (List.mem_flatMap.mpr ⟨i,m,List.mem_map.mpr ⟨x,h,rfl⟩⟩))

def feasible (is : List I) (obs : I → List X) (key : X → K) (D : Nat) :=
  Posterior.test is obs key && decide (cost is obs key ∣ D)

theorem feasibleLaw (q : 0<D) :
    feasible is obs key D=true ↔ reconstruct is obs key D := by
  rw [feasible,Bool.and_eq_true,decide_eq_true_eq,Posterior.testLaw,factorLaw,costLaw q]

theorem least (h : universal is obs key) :
    reconstruct is obs key (cost is obs key) ∧
      ∀ D, 0<D → reconstruct is obs key D → cost is obs key≤D := by
  rw [universalLaw,binaryLaw,factorLaw] at h
  exact ⟨(costLaw (costPos _ _ _)).mpr ⟨h,Nat.dvd_refl _⟩,
    fun D q p => Nat.le_of_dvd q ((costLaw q).mp p).2⟩

#print axioms least
#print axioms feasibleLaw
end Restore
end Posterior
end Occupancy
