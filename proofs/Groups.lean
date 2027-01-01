import Std
namespace Groups

/-- Positive sizes only. The left answer is success. A split gives it
    exactly one state and sends the rest to erasure. -/
inductive Cut : List Nat → List Nat → List Nat → Prop
  | nil : Cut [] [] []
  | left {xs ys zs i} : Cut xs ys zs → Cut (i::xs) (i::ys) zs
  | right {xs ys zs i} : Cut xs ys zs → Cut (i::xs) ys (i::zs)
  | peel {xs ys zs i} : Cut xs ys zs → Cut ((i+1)::xs) (1::ys) (i::zs)

inductive Plan : Nat → List Nat → Prop
  | stop {xs} : xs.sum ≤ 1 → Plan 0 xs
  | ask {t xs ys zs} : Cut xs ys zs → Plan t ys → Plan t zs → Plan (t+1) xs

variable {xs ys zs as bs cs : List Nat} {t g k : Nat}

theorem mass (h : Cut xs ys zs) : xs.sum=ys.sum+zs.sum := by
  induction h <;> simp only [List.sum_cons,List.sum_nil] <;> omega

theorem volume (h : Plan t xs) : xs.sum ≤ 2^t := by
  induction h with
  | stop m => exact m
  | ask c _ _ a b => have := mass c; rw [Nat.pow_succ]; omega

theorem append (a : Cut xs ys zs) (b : Cut as bs cs) :
    Cut (xs++as) (ys++bs) (zs++cs) := by
  induction a with
  | nil => exact b
  | left _ ih => exact .left ih
  | right _ ih => exact .right ih
  | peel _ ih => exact .peel ih

theorem goLeft (xs : List Nat) : Cut xs xs [] := by
  induction xs with
  | nil => exact .nil
  | cons _ _ ih => exact .left ih

theorem goRight (xs : List Nat) : Cut xs [] xs := by
  induction xs with
  | nil => exact .nil
  | cons _ _ ih => exact .right ih

theorem repeatAdd (a b k : Nat) :
    List.replicate (a+b) k = List.replicate a k ++ List.replicate b k := by
  induction a with
  | zero => simp
  | succ _ ih => simp only [Nat.succ_add,List.replicate_succ,ih,List.cons_append]

theorem singles (a b : Nat) : Cut (List.replicate (a+b) 1)
    (List.replicate a 1) (List.replicate b 1) := by
  rw [repeatAdd]
  simpa using append (goLeft (List.replicate a 1)) (goRight (List.replicate b 1))

theorem fill (p : Plan t xs) (room : xs.sum+g ≤ 2^t) :
    Plan t (xs++List.replicate g 1) := by
  induction p generalizing g with
  | stop _ => exact .stop (by simpa using room)
  | @ask t xs ys zs a u v l r =>
    have := mass a
    have := volume u
    have := volume v
    rw [Nat.pow_succ] at room
    let j := min g (2^t-ys.sum)
    have h : j ≤ g := Nat.min_le_left _ _
    have h' : ys.sum+j ≤ 2^t := by unfold j; omega
    have h'' : zs.sum+(g-j) ≤ 2^t := by unfold j; omega
    have c := append a (singles j (g-j))
    rw [show j+(g-j)=g by omega] at c
    exact .ask c (l h') (r h'')

inductive Small : List Nat → List Nat → Prop
  | nil : Small [] []
  | drop {xs ys j} : Small xs ys → Small xs (j::ys)
  | keep {xs ys i j} : i ≤ j → Small xs ys → Small (i::xs) (j::ys)

theorem smallSum (s : Small as xs) : as.sum ≤ xs.sum := by
  induction s <;> simp only [List.sum_cons,List.sum_nil] <;> omega

theorem restrict (s : Small as xs) (c : Cut xs ys zs) :
    ∃ bs cs, Cut as bs cs ∧ Small bs ys ∧ Small cs zs := by
  induction c generalizing as with
  | nil =>
    cases s
    exact ⟨[],[],.nil,.nil,.nil⟩
  | left _ ih =>
    cases s with
    | drop m =>
      obtain ⟨_,_,a,b,c⟩ := ih m
      exact ⟨_,_,a,.drop b,c⟩
    | keep l m =>
      obtain ⟨_,_,a,b,c⟩ := ih m
      exact ⟨_,_,.left a,.keep l b,c⟩
  | right _ ih =>
    cases s with
    | drop m =>
      obtain ⟨_,_,a,b,c⟩ := ih m
      exact ⟨_,_,a,b,.drop c⟩
    | keep l m =>
      obtain ⟨_,_,a,b,c⟩ := ih m
      exact ⟨_,_,.right a,b,.keep l c⟩
  | peel _ ih =>
    cases s with
    | drop m =>
      obtain ⟨_,_,a,b,c⟩ := ih m
      exact ⟨_,_,a,.drop b,.drop c⟩
    | @keep _ _ i _ l m =>
      obtain ⟨_,_,a,b,c⟩ := ih m
      cases i with
      | zero => exact ⟨_,_,.left a,.keep (by decide) b,.drop c⟩
      | succ i => exact ⟨_,_,.peel a,.keep (by decide) b,.keep (by omega) c⟩

theorem shrink (h : Plan t xs) (s : Small as xs) : Plan t as := by
  induction h generalizing as with
  | stop m => exact .stop (Nat.le_trans (smallSum s) m)
  | ask a _ _ l r =>
    obtain ⟨_,_,b,c,d⟩ := restrict s a
    exact .ask b (l c) (r d)

theorem fits (n : as.length ≤ g) (u : ∀ i ∈ as, i ≤ k) :
    Small as (List.replicate g k) := by
  induction g generalizing as with
  | zero =>
    have : as=[] := by simpa using n
    subst as
    exact .nil
  | succ g ih =>
    rw [List.replicate_succ]
    cases as with
    | nil => exact .drop (ih (by simp) (by simp))
    | cons i is =>
      exact .keep (u i (by simp)) (ih (by simpa using n) (fun j a => u j (by simp [a])))

#print axioms fill
#print axioms shrink
end Groups
