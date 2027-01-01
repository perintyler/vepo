import RestoreUpper
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

omit [DecidableEq X] in
theorem repeatedBlock (xs : List X) (key : X → K) (x : X) (n : Nat) :
    (block (List.map key) (draws xs n) ((List.replicate n x).map key)).length=
      (block key xs (key x)).length^n := by
  rw [blockTensor _ _ List.length_replicate]
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [List.replicate_succ,Nat.pow_succ,← ih,Nat.mul_comm]
    rfl

theorem powerCost (is : List I) (obs : I → List X) (key : X → K) (n : Nat) :
    cost is (Powers.words obs n) (List.map key)=(cost is obs key)^n := by
  apply Nat.dvd_antisymm (upper _ _ _ _)
  unfold cost
  apply joint
  · intro j m
    obtain ⟨i,_,r⟩ := List.mem_flatMap.mp m
    obtain ⟨x,h,rfl⟩ := List.mem_map.mp r
    have p := blockPos key h
    exact Nat.div_pos (Nat.gcd_le_left _ p) (Nat.gcd_pos_of_pos_left _ p)
  intro j m
  obtain ⟨i,t,r⟩ := List.mem_flatMap.mp m
  obtain ⟨x,h,rfl⟩ := List.mem_map.mp r
  rw [← fractionPower _ _ n (blockPos key h),← repeatedBlock,← show freq (draws (obs i) n) (List.replicate n x)=((obs i).count x)^n from diagonalCount _ _ _]
  apply Anonymous.multiple
  exact List.mem_flatMap.mpr ⟨i,t,List.mem_map.mpr ⟨List.replicate n x,
    (diagonal _ x h n).1,rfl⟩⟩

theorem seedProduct (q : 0<D) :
    reconstruct is (Powers.words obs n) (List.map key) D ↔
      (n=0 ∨ universal is obs key) ∧ (cost is obs key)^n ∣ D := by
  rw [costLaw q,powerCost,← factorLaw,← binaryLaw,← universalLaw,productLaw]

#print axioms seedProduct
end Restore
end Posterior
end Occupancy
