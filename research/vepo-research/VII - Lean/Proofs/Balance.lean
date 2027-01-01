import SparseSpan
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

open Classical
noncomputable def tally (xs : List X) (p : Mask X) : Nat :=
  (xs.filter (fun x => decide (p x))).length

def Law (xs ys : List X) :=
  ∀ p, tally xs p * ys.length=tally ys p * xs.length

def Flat (xs : List X) :=
  ∀ x∈xs, ∀ y∈xs, tally xs (Eq x)=tally xs (Eq y)

theorem total (xs : List X) (p : Mask X) :
    0<tally xs p ↔ Hit (fun x => x∈xs) p := by
  simp [tally,List.length_pos_iff,Hit]

theorem positive {xs ys : List X} (a : xs≠[]) (b : ys≠[]) (h : Law xs ys) (p) :
    Hit (fun x => x∈xs) p ↔ Hit (fun y => y∈ys) p := by
  have eq := congrArg (fun n => 0<n) (h p)
  simpa [Nat.mul_pos_iff_of_pos_right,List.length_pos_iff,a,b,total] using eq

theorem countAt (xs : List X) (x : X) : tally xs (Eq x)=xs.count x := by
  induction xs with
  | nil => rfl
  | cons y ys ih =>
    by_cases t : y=x
    · subst y; simp [tally,← ih]
    · simp [tally,t,Ne.symm t] at ih ⊢; exact ih

theorem swapCounts (xs ys : List X) :
    (xs.map (fun x => ys.count x)).sum=(ys.map (fun y => xs.count y)).sum := by
  induction xs with
  | nil =>
    induction ys with
    | nil => rfl
    | cons y ys ih => simpa using ih
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons,ih]
    clear ih
    induction ys with
    | nil => simp
    | cons y ys ih =>
      simp only [List.map_cons,List.sum_cons,List.count_cons] at ih ⊢
      by_cases e : x=y
      · subst x; simp at ih ⊢; omega
      · simp [e,Ne.symm e] at ih ⊢; omega

theorem repeated (xs : List X) (f : X → Nat) (n : Nat) (h : ∀ x∈xs, f x=n) :
    (xs.map f).sum=n * xs.length := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons,List.length_cons,h x (by simp),
      ih (fun y m => h y (by simp [m])),Nat.mul_succ,Nat.add_comm]

theorem fromPoints (xs ys : List X)
    (h : ∀ x, xs.count x * ys.length=ys.count x * xs.length) : Law xs ys := by
  intro p
  let l := List.replicate ys.length xs
  let r := List.replicate xs.length ys
  have times (n) (ws : List X) (x : X) :
      (List.replicate n ws).flatten.count x=ws.count x * n := by
    induction n <;> simp_all [List.replicate_succ,Nat.mul_succ,Nat.add_comm]
  have mult (n) (ws : List X) :
      tally (List.replicate n ws).flatten p=tally ws p * n := by
    induction n <;> simp_all [List.replicate_succ,Nat.mul_succ,Nat.add_comm,tally]
  have perm : l.flatten.Perm r.flatten :=
    List.perm_iff_count.mpr (fun x => by simp only [l,r,times,h x])
  rw [← mult,← mult]
  exact (perm.filter _).length_eq

theorem flatLaw {xs ys : List X} (a : Flat xs) (b : Flat ys)
    (h : ∀ x, x∈xs ↔ x∈ys) : Law xs ys := by
  apply fromPoints
  intro x
  by_cases m : x∈xs
  · have n := (h x).mp m
    have q := swapCounts ys xs
    rw [repeated _ _ (xs.count x) (fun y r => by
          simpa only [countAt] using a y ((h y).mpr r) x m),
        repeated _ _ (ys.count x) (fun y r => by
          simpa only [countAt] using b y ((h y).mp r) x n)] at q
    exact q
  · simp [List.count_eq_zero.mpr m,List.count_eq_zero.mpr (mt (h x).mpr m)]
#print axioms flatLaw
end Orbit
end Menus

