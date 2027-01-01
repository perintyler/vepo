import DualCheck
import BatchHistory
namespace Envelope
namespace Receipt
open Counts Winners Guarded Duel
variable {H G : Row} {I : Nat → Prop} {ids ls rs ys : Word} {B k : Nat} {T U : Table}
  {b : Bool}

structure Form where
  sameReach : Bool
  cols : Word
  rows : System Nat

def matrix (T U : Table) (ids ls rs : Word) : Form :=
  let a := Batch.compile (Batch.side T U ids ls rs ++ Batch.side U T ids rs ls)
  ⟨(mismatch T U ids).isNone, a.cols,
    Winners.hit a.marked :: a.rows.map fun f => ⟨f,0⟩⟩

def answer (m : Form) :=
  m.sameReach && !(solve m.cols m.rows).isSome

def verify (m : Form) (equal : Bool) (ys : Word) :=
  if m.sameReach then Dual.check m.cols m.rows (!equal) ys else !equal && ys.isEmpty

def find (m : Form) (equal : Bool) :=
  if m.sameReach then Dual.find m.cols m.rows (!equal) else if equal then none else some []

def size (m : Form) (equal : Bool) (k : Nat) (ys : Word) :=
  if m.sameReach then Dual.Small m.cols m.rows (!equal) k ys else ys=[]

theorem exactAnswer (m : Form) :
    (∃ ys, verify m b ys = true) ↔ answer m = b := by
  cases h : m.sameReach <;> cases b <;> simp [verify,answer,h,Dual.decides]

theorem useful (m : Form) :
    (find m b).isSome = true ↔ answer m = b := by
  cases h : m.sameReach <;> cases b <;> simp [find,answer,h,Dual.availability]

theorem accepts (m : Form) (a : find m b = some ys) : verify m b ys = true := by
  unfold find at a
  unfold verify
  split at a <;> rename_i e
  · rw [ite_eq_left e]
    exact Dual.decoder a
  rw [ite_eq_right e]
  cases b <;> simp_all

theorem small (m : Form) (a : Short.Fits m.cols k m.rows) (l : 1≤k) :
    answer m = b ↔ ∃ ys, verify m b ys = true ∧ size m b k ys := by
  cases h : m.sameReach <;> cases b <;> simp [answer,verify,size,h,← Dual.bounded a l]

theorem claim (a : Bound I H B) (d : Bound I G B) (h : Valid H I T) (g : Valid G I U)
    (p : Listed I H ids ls) (r : Listed I G ids rs) :
    (∃ ys, verify (matrix T U ids ls rs) b ys = true) ↔
    (Substitutable I H G ↔ b = true) := by
  rw [exactAnswer,← Batch.history verified h g p r a d]
  change answer (matrix T U ids ls rs) = b ↔
    (answer (matrix T U ids ls rs) = true ↔ b = true)
  exact Bool.eq_iff_iff

open Duel.Data
def input (ids ls rs : Word) (T U : Table) :=
  matrix (restrict ls T) (restrict rs U) ids ls rs

theorem finite :
    (∃ ys, verify (input ids ls rs T U) b ys = true) ↔
    (Substitutable (visible ids) (row ids ls T) (row ids rs U) ↔ b = true) :=
  claim (bounded (.inl rfl)) (bounded (.inr rfl)) valid valid listedData listedData

#print axioms claim
#print axioms finite
#print axioms small
end Receipt
end Envelope
