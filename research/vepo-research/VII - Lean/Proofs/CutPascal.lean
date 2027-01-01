import CutRank
namespace Multilinear
namespace Cut
open Staircase Shared.Profiles.Linear
variable {p q n k d : Nat} {x y s t : Word} {f g : Signal} {fs : List Signal}

def binomial : Nat → Nat → Nat
  | _,0 => 1
  | 0,_+1 => 0
  | n+1,i+1 => binomial n (i+1)+binomial n i

def below (n : Nat) : Nat → Nat
  | 0 => 0
  | j+1 => below n j + binomial n j

theorem pascal (n i : Nat) : (cube n).countP (fun x => decide (size x=i))=binomial n i := by
  induction n generalizing i with
  | zero => cases i <;> simp [cube,size,binomial]
  | succ n ih =>
    rw [cube,List.countP_append,List.countP_map,List.countP_map]
    have e : (fun x => decide (size x=i)) ∘ (false::·)=(fun x => decide (size x=i)) := by
      funext x
      apply Bool.eq_iff_iff.mpr;simp only [Function.comp_apply,decide_eq_true_eq];simp [size]
    rw [e,ih]
    cases i with
    | zero =>
      have p : (cube n).countP ((fun x => decide (size x=0)) ∘ (true::·))=0 := by
        apply List.countP_eq_zero.mpr
        simp [size]
      rw [p,Nat.add_zero]
      cases n <;> rfl
    | succ i =>
      have p : (fun x => decide (size x=i+1)) ∘ (true::·)=(fun x => decide (size x=i)) := by
        funext x
        apply Bool.eq_iff_iff.mpr;simp only [Function.comp_apply,decide_eq_true_eq];simp [size]
      rw [p,ih,binomial]

theorem sumLaw (n j : Nat) : rows size (cube n) j=below n j := by
  induction j with
  | zero => exact List.countP_eq_zero.mpr (by simp)
  | succ j ih =>
    rw [below,← ih,← pascal]
    unfold rows
    generalize cube n=xs
    induction xs with
    | nil => rfl
    | cons x xs step =>
      rw [List.countP_cons,List.countP_cons,List.countP_cons]
      simp only [decide_eq_true_eq]
      split <;> split <;> split <;> omega

theorem colLaw (n d j : Nat) : cols size (cube n) d j=below n (d+1-j) := by
  rw [← sumLaw]
  apply List.countP_congr
  intro s _
  simp
  omega

def formula (p q d : Nat) :=
  minThrough (fun j => below p j + below q (d+1-j)) (d+1)

theorem equals (p q d : Nat) : bound p q d=formula p q d := by
  simp [bound,price,formula,sumLaw,colLaw]

theorem exactPrice (p q d : Nat) :
    (∀ f, degreeLE (p+q) d f → width p q f (formula p q d)) ∧
    (∃ f, degreeLE (p+q) d f ∧ ∀ k, width p q f k ↔ formula p q d≤k) := by
  rw [← equals]
  exact ⟨fun _ h => upperBound h,sharpBound p q d⟩

#print axioms exactPrice
end Cut
end Multilinear
