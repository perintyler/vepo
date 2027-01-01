import TransitionSide
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def value (T b : Nat) (us : List Nat) := total us (fun i => lo T i b)

theorem compute (w : (world m j d us).length=T) :
    gain (world m j d us) b=value T b (book m j d us) := by
  unfold value
  rw [← tallyLaw _ 0]
  apply addExt
  intro x _
  have l : (world m j d us).count x≤T := w ▸ List.count_le_length
  rw [weight,w]
  exact (congrArg (fun z : Int => z^b) (Int.natCast_sub l)).symm

theorem lowPrice (m j d T b : Nat) :
    value T b (book m j d low)=
      (4*(m:Int)+4*d)*lo T 4 b+3*j*lo T 3 b+6*d*lo T 2 b := by
  rw [value,bookValue]
  simp [total,low,add]
  grind

theorem highPrice (m j d T b : Nat) :
    value T b (book m j d high)=
      4*m*lo T 4 b+(3*(j:Int)+9*d)*lo T 3 b+d*hi T b := by
  rw [value,bookValue]
  simp [total,high,add,hi]
  grind

theorem falls {i j : Nat} (e : i≤j) : lo T j b≤lo T i b :=
  power (by omega) (by omega) b

theorem pos (T i b : Nat) : 0≤lo T i b := Int.pow_nonneg (by omega)

#print axioms lowPrice
#print axioms highPrice
end Transition
end Marginal
end Occupancy
