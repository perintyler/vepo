import ForkAdaptive
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

variable {Q : Type} {f : Nat → Q → Bool} {xs ys : Word} {qs : List Q}

def gap (f : Nat → Q → Bool) (i j : Nat) (qs : List Q) :=
  qs.countP (fun q => f i q != f j q)

def Fixed (xs : Word) (f : Nat → Q → Bool) (e : Nat) (qs : List Q) :=
  ∀ i∈xs, ∀ j∈xs, i≠j → e<gap f i j qs

def MatchAfter (f : Nat → Q → Bool) (i j : Nat) : List Q → Nat → Prop
  | [],_ => True
  | q::qs,e => (f i q=f j q ∧ MatchAfter f i j qs e) ∨
      (0<e ∧ MatchAfter f i j qs (e-1))

theorem marked : MatchAfter f i j qs e ↔ gap f i j qs≤e := by
  induction qs generalizing e with
  | nil => simp [MatchAfter,gap]
  | cons q qs ih =>
    rw [MatchAfter,ih,ih]
    simp only [gap,List.countP_cons,bne_iff_ne]
    by_cases h : f i q=f j q <;> simp [h] <;> omega

theorem atMost (a : Q → Nat) (d : ∀ q, a q≠i → a q≠j → f i q=f j q) :
    gap f i j qs ≤ (qs.map a).count i+(qs.map a).count j := by
  induction qs with
  | nil => simp [gap]
  | cons q qs ih =>
    simp only [gap,List.countP_cons,List.map_cons,List.count_cons,beq_iff_eq,bne_iff_ne] at *
    specialize d q
    grind

def mass (xs ys : Word) := (xs.map (fun i => ys.count i)).sum

theorem increment : mass xs (i::ys) = mass xs ys + xs.count i := by
  induction xs with
  | nil => simp [mass]
  | cons x xs ih =>
    simp only [mass,List.map_cons,List.sum_cons,List.count_cons,beq_iff_eq] at *
    grind

theorem unit (a : xs.Nodup) : xs.count i≤1 := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.nodup_cons] at a
    by_cases t : x=i
    · subst x;simp [List.count_eq_zero_of_not_mem a.1]
    simpa [List.count_cons,t] using ih a.2

theorem capacity (a : xs.Nodup) : mass xs ys≤ys.length := by
  induction ys with
  | nil => induction xs <;> simp_all [mass]
  | cons y ys ih =>
    rw [increment,List.length_cons]
    exact Nat.add_le_add ih (unit a)

theorem floorCost (a : ∀ i∈xs, m≤ys.count i) : xs.length*m≤mass xs ys := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.length_cons,Nat.succ_mul,Nat.add_comm]
    exact Nat.add_le_add (a x List.mem_cons_self) (ih (fun _ v => a _ (List.mem_cons_of_mem _ v)))

#print axioms marked
#print axioms capacity
end ForkTests
end Envelope
