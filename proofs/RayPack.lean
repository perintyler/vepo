import RayBasic
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

def allows (I : Nat → Prop) (D : Nat) : Token → Prop
  | .old i => I i
  | .pair i j d => I i ∧ I j ∧ d≤D
  | .tick i => I i

def real : Token → Bool
  | .tick _ => false
  | _ => true

def size (xs : List Token) := (xs.filter real).length

def ready (D i : Nat) (xs : List Token) := ∃ j d, D≤d ∧ Token.pair i j d∈xs

def guard (D : Nat) (xs : List Token) := ∀ i, Token.tick i∈xs → ready D i xs

def admissible (I : Nat → Prop) (D : Nat) (xs : List Token) :=
  (∀ t∈xs, allows I D t) ∧ guard D xs ∧ hasOld xs ∧ 2≤size xs

def test (I : Nat → Prop) (D : Nat) (T U : Table) :=
  ∀ xs, admissible I D xs → ∀ c, first (bill (price T) xs) c ↔ first (bill (price U) xs) c

theorem appendBill (T : Table) (xs ys : List Token) :
    bill (price T) (xs++ys) c=add (bill (price T) xs c) (bill (price T) ys c) := by
  induction xs with
  | nil => exact (zero _).symm
  | cons t xs ih => rw [List.cons_append,bill,ih,bill,assoc]

theorem perm (T : Table) (p : xs.Perm ys) :
    bill (price T) xs c=bill (price T) ys c := by
  induction p with
  | nil => rfl
  | cons t _ ih => rw [bill,bill,ih]
  | swap => simp only [bill];rw [left]
  | trans _ _ ih gh => exact ih.trans gh

theorem sizePlus : size (xs++ys)=size xs+size ys := by simp [size]

theorem readyPlus : ready D i (xs++ys) ↔ ready D i xs ∨ ready D i ys := by
  simp only [ready,List.mem_append,and_or_left,exists_or]

theorem guardPlus (h : guard D xs) (g : guard D ys) : guard D (xs++ys) := by
  intro i m
  exact readyPlus.mpr ((List.mem_append.mp m).imp (h i) (g i))

def packOne (D : Nat) : Token → List Token
  | .pair i j d => List.replicate (d-D) (.tick i) ++ [.pair i j (min d D)]
  | t => [t]

def pack (D : Nat) (xs : List Token) := xs.flatMap (packOne D)

theorem oneLaw (h : short T D) :
    bill (price T) (packOne D t) c=price T t c := by
  have singleton (a : Token) : bill (price T) [a] c=price T a c := by
    rw [bill,bill,comm,zero]
  cases t with
  | old _ | tick _ => exact singleton _
  | pair i j d =>
    rw [packOne]
    by_cases a : d≤D
    · simpa [Nat.sub_eq_zero_of_le a,Nat.min_eq_left a] using singleton (.pair i j d)
    rw [Nat.min_eq_right (by omega)]
    obtain ⟨n,rfl⟩ : ∃ n, d=D+n := ⟨d-D,by omega⟩
    rw [Nat.add_sub_cancel_left]
    clear a
    induction n with
    | zero => exact singleton _
    | succ n ih =>
      rw [List.replicate_succ,List.cons_append,bill,ih,Nat.add_succ,step h (by omega)]

theorem packLaw (h : short T D) :
    bill (price T) (pack D xs) c=bill (price T) xs c := by
  induction xs with
  | nil => rfl
  | cons t xs ih =>
    change bill _ (packOne D t ++ pack D xs) c=_
    rw [appendBill,ih,oneLaw h,bill]

#print axioms packLaw
end Rays
end LiteralTest
end Envelope
