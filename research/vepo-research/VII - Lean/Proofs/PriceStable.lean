import PriceCredit
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem top (h : Bounded xs k) (x : X) (s : Same k (profile xs) (profile ys)) :
    peak xs ≤ peak ys := by
  obtain ⟨a,r,_⟩ := frequent xs x
  apply Nat.le_of_not_gt
  intro t
  have b := s (peak xs) (by omega) (peakBound h x)
  have p : a ∈ xs := by
    apply Classical.byContradiction
    intro u
    rw [List.count_eq_zero_of_not_mem u] at r
    omega
  have z : profile ys (peak xs)=0 := by
    unfold profile bucket
    rw [addExt (g:=fun _ => 0) (fun y _ => by
      have l := (frequent ys x).choose_spec.2 y
      simp [show ys.count y≠peak xs by omega]),constant,Int.mul_zero]
  have l (zs : List X) : 0 ≤ bucket (fun y => xs.count y) zs (peak xs) ∧
      (a ∈ zs → 0 < bucket (fun y => xs.count y) zs (peak xs)) := by
    unfold bucket
    induction zs with
    | nil => simp [add]
    | cons y zs ih =>
      rw [add,List.mem_cons]
      split <;> grind
  have u := (l (Cache.pack id xs)).2 ((member xs a).mpr p)
  unfold profile at b z
  omega

theorem equalCredit (s : Same k f g) : credit k f = credit k g := by
  apply Occupancy.ext
  intro i t
  by_cases u : i=0
  · simp [u,half]
  rw [s i (by omega) (by omega)]

theorem stable (h : Bounded xs k) (g : Bounded ys k) (e : xs.length=ys.length)
    (x : X) (s : Same k (profile xs) (profile ys)) : cost xs = cost ys := by
  have t := equalCredit s
  rw [balance h,balance g] at t
  have u := top h x s
  have v := top g x (fun i a b => (s i a b).symm)
  unfold cost
  rw [show peak xs = peak ys by omega,show pairs xs (unique xs)=pairs ys (unique ys) by omega,e]

#print axioms stable
end Price
end Occupancy
