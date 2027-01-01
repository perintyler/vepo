import SuffixStates
import GraphRaw
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

theorem distanceLaw {E : Network} :
    x∈distances m g E ↔ allowed m g (edge E) x := by
  rw [distances,List.mem_eraseDups,rawLaw];rfl

theorem uniqueDistances (m g : Nat) (E : Network) : (distances m g E).Nodup :=
  CutModel.Alignment.Residual.distinct _

theorem distanceCap (m g : Nat) (E : Network) :
    2*(distances m g E).length≤(order m)^2 := by
  have h : distances m g E ⊆ raw m g E m := fun _ u => List.mem_eraseDups.mp u
  have b := Nat.le_trans ((uniqueDistances m g E).length_le_of_subset h) (rawSize m g m E)
  apply Nat.le_trans (Nat.mul_le_mul_left 2 b)
  rw [pairsLaw,Nat.pow_two]
  unfold order
  exact Nat.mul_le_mul (by omega) (by omega)

#print axioms distanceCap
end Graph
end Layers
end EndTrim
