import TransitionDesign
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def tail (m j d : Nat) (us : List Nat) :=
  emit ((shared m j).length) (repeatBlock d us)

theorem worldLaw (m j d : Nat) (us : List Nat) :
    world m j d us=emit 0 (shared m j)++tail m j d us := by
  rw [world,book,join,Nat.zero_add];rfl

theorem apart (m j d : Nat) (us : List Nat) :
    ∀ x∈emit 0 (shared m j), x∉tail m j d us := by
  intro x h p
  have := between h
  have := between p
  omega

theorem rareSize (m j d : Nat) (v : us=low ∨ us=high) :
    (tail m j d us).length=10*d := by
  have l := congrArg List.length (worldLaw m j d us)
  unfold world at l
  rw [length,(parts ..).2,List.length_append,length] at l
  have y : us.sum=10 := by rcases v with rfl|rfl <;> rfl
  rw [y,Nat.mul_comm d] at l
  simp [shared] at l
  omega

def requirement (T b n : Nat) := T≤60*n ∨ hi T b≤240*n*lo T 4 b

theorem lower (t : 64≤T) (h : Design T b m j d) (e : T≤3*n*(10*d)) : requirement T b n := by
  by_cases l : T≤60*n
  · exact Or.inl l
  right
  apply Int.le_of_mul_le_mul_left (a:=(T:Int)) _ (by omega)
  have a : (T:Int)≤30*(n:Int)*d := by
    have z : T≤30*n*d := by rw [show 30*n*d=3*n*(10*d) by grind];exact e
    simpa using Int.ofNat_le.mpr z
  have p : 0≤hi T b := pos T 1 b
  have y := Int.mul_le_mul_of_nonneg_right a p
  have q := Int.mul_le_mul_of_nonneg_left h.small (Int.natCast_nonneg n)
  have u := Int.mul_le_mul_of_nonneg_right (show 60*(n:Int)≤T by omega) p
  grind

#print axioms lower
end Transition
end Marginal
end Occupancy
