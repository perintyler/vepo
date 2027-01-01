import Digits
namespace Occupancy
namespace Single
variable {T b j m : Nat} {f : Row}

open Batch
variable {X Y : Type} [DecidableEq X] [DecidableEq Y]

theorem trivialBound (xs : List X) : Bounded xs xs.length :=
  fun _ _ => List.count_le_length

theorem explicit (xs : List X) (a : xs.length=T) (h : Enough T b) :
    Same T (decode T b (occupancy xs b)) (profile xs) := by
  subst T
  rw [← matchesDraws (trivialBound xs)]
  exact recover (valid (trivialBound xs)) h

theorem singleLaw (xs : List X) (ys : List Y) (a : xs.length=T)
    (d : ys.length=T) (h : Enough T b) :
    occupancy xs b=occupancy ys b ↔ Same T (profile xs) (profile ys) := by
  constructor
  · intro e i l u
    have x := explicit xs a h i l u
    rw [e] at x
    exact x.symm.trans (explicit ys d h i l u)
  · intro e
    rw [← matchesDraws (trivialBound xs),← matchesDraws (trivialBound ys),a,d]
    exact sameForecast e _ _

theorem everything (xs : List X) (ys : List Y) (a : xs.length=T)
    (d : ys.length=T) (h : Enough T b) (e : occupancy xs b=occupancy ys b) :
    ∀ j, occupancy xs j=occupancy ys j := by
  have v := (singleLaw xs ys a d h).mp e
  intro j
  rw [← matchesDraws (trivialBound xs),← matchesDraws (trivialBound ys),a,d]
  exact sameForecast v _ _

theorem batch (xs : List X) (e : xs.length=T) (p : 0<T) (u : T/2+1<2^m) (a : T*m≤b) :
    Same T (decode T b (occupancy xs b)) (profile xs) :=
  explicit xs e (large p u a)
#print axioms singleLaw
#print axioms batch
end Single
end Occupancy
