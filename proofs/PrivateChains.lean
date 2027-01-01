import LongLaw
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}

def port (d i : Nat) : Nat → Nat
  | 0 => i
  | n+1 => 2*d+1+d*n+i

def roof (k d : Nat) := 2*d+1 + d*(k+1)

theorem separate (a : i<d) : port d i n < d ∨ 2*d < port d i n := by
  cases n <;> simp [port] <;> omega

theorem order (a : i<d) (_b : j<d) (e : n<m) :
    port d i n < port d j m := by
  cases m with
  | zero => omega
  | succ m =>
    cases n with
    | zero => simp [port];omega
    | succ n =>
      have t := Nat.mul_le_mul_left d (show n+1≤m by omega)
      rw [Nat.mul_succ] at t
      simp only [port]
      omega

theorem injective (a : i<d) (b : j<d) (e : port d i n = port d j m) :
    i=j ∧ n=m := by
  have z : n=m := by
    apply Nat.le_antisymm
    · exact Nat.le_of_not_gt fun l => by have := order b a l;omega
    exact Nat.le_of_not_gt fun l => by have := order a b l;omega
  subst m
  cases n <;> simp [port] at * <;> omega

theorem fits (a : i<d) (l : n ≤ k+1) : port d i n < roof k d := by
  have h := order (j:=0) a (by omega) (Nat.lt_succ_of_le l)
  simpa [port,roof] using h

inductive Edge (k d : Nat) (keep : Bool) : Nat → Nat → Prop
  | link {i n : Nat} : i<d → n≤k → Edge k d keep (port d i n) (port d i (n+1))
  | rival {i j : Nat} : i<d → j<d → Edge k d keep (port d i (price k j i - 1)) (d+j)
  | special {i : Nat} : i<d → keep=true → Edge k d keep (port d i k) (2*d)

def rank (k d c : Nat) := if d≤c ∧ c≤2*d then roof k d else c

theorem ranked {keep} (e : Edge k d keep i j) :
    i<roof k d ∧ j<roof k d ∧ rank k d i < rank k d j := by
  have r {x n} (h : x<d) : rank k d (port d x n) = port d x n := by
    have := separate (n:=n) h
    unfold rank;split <;> omega
  have b : 2*d < roof k d := by unfold roof;omega
  cases e with
  | link a l => rw [r a,r a];exact ⟨fits a (by omega),fits a (by omega),order a a (by omega)⟩
  | @rival i j a l =>
    have p : price k j i - 1 ≤ k+1 := by unfold price;grind
    rw [r a]
    have := fits a p
    unfold rank;split <;> omega
  | special a _ =>
    rw [r a]
    have := fits (n:=k) (k:=k) a (by omega)
    unfold rank;split <;> omega

#print axioms ranked
end Length
end Envelope
