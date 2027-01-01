import ForkBaseline
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

variable {Q : Type} {f : Nat → Q → Bool} {xs ys : Word} {qs : List Q}

variable {α β : Type}
def stretch (m : Nat) (ts : List α) := ts.flatMap (List.replicate m)

theorem copies (m : Nat) (ts : List α) : (stretch m ts).length=ts.length*m := by
  induction ts with
  | nil => simp [stretch]
  | cons a ts ih =>
    simp only [stretch,List.flatMap_cons,List.length_append,List.length_replicate] at *
    rw [ih,List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem times (m : Nat) : (stretch m xs).count i=xs.count i*m := by
  induction xs with
  | nil => simp [stretch]
  | cons x xs ih =>
    simp only [stretch,List.flatMap_cons,List.count_append,List.count_replicate] at *
    rw [ih,List.count_cons,Nat.add_mul]
    split <;> simp [Nat.add_comm]

theorem selectCost (m : Nat) (a : i∈xs) : m≤(stretch m xs).count i := by
  rw [times]
  exact Nat.le_trans (show m≤1*m by simp)
    (Nat.mul_le_mul_right m (List.count_pos_iff.mpr a))

def arranged (n e : Nat) := List.replicate (lo e) 0 ++ stretch (hi e) (List.range' 2 n)

theorem paid : (arranged n e).length=toll n e := by simp [arranged,copies,toll]

theorem covers : arranged n e ⊆ labels n := by
  intro x t
  simp [arranged,stretch] at t
  simp [labels]
  grind

theorem oneCost (a : i∈labels n) :
    (if i=0 then lo e else hi e) ≤ (arranged n e).count i := by
  rw [arranged,List.count_append,List.count_replicate]
  split
  · subst i;simp
  rename_i v
  have := selectCost (hi e) ((List.mem_cons.mp a).resolve_left v)
  omega

theorem twoCost (a : i∈labels n) (b : j∈labels n) (v : i≠j) :
    e<(arranged n e).count i+(arranged n e).count j := by
  have g := oneCost (e:=e) a
  have h := oneCost (e:=e) b
  unfold hi lo at g h
  split at g <;> split at h <;> omega

def singles (i j : Nat) := decide (i=j)

theorem charge (v : i≠j) :
    gap singles i j xs=xs.count i+xs.count j := by
  induction xs with
  | nil => simp [gap]
  | cons x xs ih =>
    simp only [singles,gap,List.countP_cons,List.count_cons,beq_iff_eq] at *
    by_cases g : i=x
    · subst x;simp [v,Ne.symm v,ih];omega
    by_cases h : j=x
    · subst x;simp [v,Ne.symm v,ih];omega
    simp [g,h,Ne.symm g,Ne.symm h,ih]

#print axioms charge
#print axioms twoCost
end ForkTests
end Envelope
