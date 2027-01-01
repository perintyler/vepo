import Middle
namespace PairBound

def wt (q a b : Nat) := fact q / bin (a+b) a

theorem normalize {q a b} (s : a+b≤q) :
    wt q a b * bin (a+b) a = fact q := by
  unfold wt
  apply Nat.div_mul_cancel
  apply Nat.dvd_trans _ (factDiv s)
  exact ⟨_,(factorial a b).symm⟩

theorem expand {q a b} (s : a+b≤q) :
    wt q a b * fact (a+b) = fact q * (fact a * fact b) := by
  rw [← factorial a b,← Nat.mul_assoc,normalize s]

theorem first {q a b} (s : a+1+b≤q) :
    (a+1)*wt q a b = (a+1+b)*wt q (a+1) b := by
  apply Nat.eq_of_mul_eq_mul_left (factPos (a+b))
  have e := expand s
  rw [show a+1+b=(a+b)+1 by omega, fact.eq_2 (a+b), fact.eq_2 a] at e
  calc
    _ = (a+1)*(wt q a b * fact (a+b)) := by ac_rfl
    _ = fact q * ((a+1)*fact a * fact b) := by rw [expand (by omega : a+b≤q)]; ac_rfl
    _ = _ := by rw [← e, show a+1+b=a+b+1 by omega]; ac_rfl

open Classical
variable {X I : Type}

def total (xs : List X) (f : X → Nat) := (xs.map f).sum

noncomputable def number (xs : List X) (p : X → Prop) :=
  (xs.filter fun x => decide (p x)).length

theorem addFirst (x : X) (xs : List X) (f : X → Nat) :
    total (x::xs) f=f x+total xs f := by simp [total]

theorem const (xs : List X) (k : Nat) : total xs (fun _ => k)=xs.length*k := by
  induction xs with
  | nil => simp [total]
  | cons _ _ ih => rw [addFirst,ih,List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem plus (xs : List X) (f g : X → Nat) :
    total xs (fun x => f x+g x) = total xs f + total xs g := by
  induction xs with
  | nil => simp [total]
  | cons _ _ ih => rw [addFirst,addFirst,addFirst,ih]; omega

theorem linear (xs : List X) (f : X → Nat) (k : Nat) :
    total xs f*k = total xs (fun x => f x*k) := by
  induction xs with
  | nil => simp [total]
  | cons _ _ ih => rw [addFirst,Nat.add_mul,ih,addFirst]

theorem monotone {xs : List X} {f g : X → Nat} (p : ∀ x∈xs, f x≤g x) :
    total xs f ≤ total xs g := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    rw [addFirst,addFirst]
    exact Nat.add_le_add (p x (by simp)) (ih (fun y hy => p y (by simp [hy])))

theorem same {xs : List X} {f g : X → Nat} (p : ∀ x∈xs, f x=g x) :
    total xs f = total xs g :=
  Nat.le_antisymm (monotone fun x h => Nat.le_of_eq (p x h)) (monotone fun x h => Nat.le_of_eq (p x h).symm)

theorem swap (xs : List X) (is : List I) (f : X → I → Nat) :
    total xs (fun x => total is (f x)) = total is (fun i => total xs (fun x => f x i)) := by
  induction xs with
  | nil => simpa [total] using (const is 0).symm
  | cons x xs ih =>
    rw [addFirst,ih,← plus]
    exact same fun i _ => (addFirst x xs (fun y => f y i)).symm

theorem select (xs : List X) (p : X → Prop) (f : X → Nat) :
    total (xs.filter fun x => decide (p x)) f = total xs (fun x => if p x then f x else 0) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    by_cases z : p x <;> simp [z,addFirst,ih]

theorem indicate (xs : List X) (p : X → Prop) (k : Nat) :
    total xs (fun x => if p x then k else 0) = number xs p*k := by
  rw [← select xs p (fun _ => k),const]; rfl

theorem debit {xs : List X} {x} (e : x∈xs) (p : X → Prop) :
    number (xs.erase x) p + (if p x then 1 else 0) = number xs p := by
  have h := List.perm_cons_erase e
  have a := (h.filter (fun y => decide (p y))).length_eq
  by_cases z : p x <;> simp [number,z] at * <;> omega

#print axioms first
end PairBound
