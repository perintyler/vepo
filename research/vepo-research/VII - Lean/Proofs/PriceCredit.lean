import TableBoundary
import HistogramOptimum
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

def half (i : Nat) : Int := ↑(i/2)
def credit (k : Nat) (f : Row) := sum (k+1) (fun i => f i * half i)

theorem dedup (xs : List X) : unique xs=Cache.pack id xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [Histogram.unique,Cache.pack,ih]
    simp only [id_eq,member]

theorem count (xs ys : List X) :
    add ys (fun x => half (xs.count x))=↑(pairs xs ys) := by
  unfold pairs
  induction ys with
  | nil => rfl
  | cons x ys ih => simp [add,ih,half] at *

theorem balance (h : Bounded xs k) :
    credit k (profile xs) = ↑(pairs xs (unique xs)) := by
  unfold credit profile
  rw [collect _ _ half k (fun x r => h x ((member _ _).mp r)),count,dedup]

theorem peakBound (h : Bounded xs k) (x : X) : peak xs ≤ k := by
  obtain ⟨y,e,_⟩ := frequent xs x
  by_cases p : y ∈ xs
  · rw [← e];exact h y p
  rw [← e,List.count_eq_zero_of_not_mem p]
  omega

omit [DecidableEq X] in
theorem tabulate (xs : List X) (x : X) :
    ∃ F : Nat → X, outputs xs.length F=xs := by
  refine ⟨fun i => xs[i-1]?.getD x,?_⟩
  unfold outputs PrivateQuery.labels
  apply List.ext_getElem (by simp)
  intro i _ h
  rw [List.getElem_map,List.getElem_range']
  simp [Nat.add_comm,List.getElem?_eq_getElem h]

theorem room (xs : List X) (x : X) : 2*pairs xs (unique xs) ≤ xs.length := by
  obtain ⟨F,t⟩ := tabulate xs x
  have z := Classes.limit (Histogram.maximum F
    (xs:=PrivateQuery.labels xs.length) List.nodup_range').1 List.nodup_range'
  unfold outputs at t
  rw [t] at z
  simpa [PrivateQuery.labels] using z

theorem many (h : Bounded xs k) (x : X) (u : 3*k≤xs.length) :
    cost xs = Classes.packed xs.length (pairs xs (unique xs)) := by
  have := peakBound h x
  have := room xs x
  unfold cost FixedLoss.need Classes.packed
  split <;> omega

#print axioms balance
#print axioms many
end Price
end Occupancy
