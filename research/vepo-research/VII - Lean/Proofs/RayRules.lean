import RayGates
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Decide
open Counts Counts.Alphabet
variable {ids targets : Word} {d : Nat}

def missAt (T : Table) (c : Nat) := fun t => (price T t c).isNone
def absent (T : Table) (c : Nat) := count (missAt T c) 1
def present (T : Table) (c : Nat) := forbid (missAt T c)

def beats (T : Table) (c d : Nat) : Rule Token :=
  ⟨fun t => ((price T t d).getD 0 : Int)-(price T t c).getD 0, if c≤d then 0 else 1⟩

theorem missing : met xs (absent T c) ↔ bill (price T) xs c=none := by
  rw [absent,requireLaw]
  induction xs with
  | nil => simp [bill]
  | cons t xs ih =>
    rw [bill]
    simp only [List.mem_cons,or_and_right,exists_or,exists_eq_left,ih]
    unfold missAt
    cases price T t c <;> cases bill (price T) xs c <;> simp [add]

theorem feasible : met xs (present T c) ↔ ∃ k, bill (price T) xs c=some k := by
  rw [present,forbidLaw,← requireLaw]
  change (¬met xs (absent T c)) ↔ _
  rw [missing]
  cases bill (price T) xs c <;> simp

theorem difference (p : bill (price T) xs c=some n) (q : bill (price T) xs d=some m) :
    (xs.map (beats T c d).coeff).sum=(m:Int)-n := by
  induction xs generalizing n m with
  | nil => simp [bill] at p q;simp [← p,← q]
  | cons t xs ih =>
    rw [bill] at p q
    cases a : price T t c <;> cases b : bill (price T) xs c <;> simp [a,b,add] at p
    cases e : price T t d <;> cases f : bill (price T) xs d <;> simp [e,f,add] at q
    rw [List.map_cons,List.sum_cons,ih b f]
    simp only [beats,a,e,Option.getD_some]
    omega

theorem prefers (p : bill (price T) xs c=some n) (q : bill (price T) xs d=some m) :
    met xs (beats T c d) ↔ Before n c m d := by
  rw [met,difference p q]
  simp only [beats,Before]
  split <;> omega

def covers (T : Table) (targets : Word) := ∀ i c n, T i c=some n → c∈targets

theorem listed (z : hasOld xs) (h : covers T targets) (p : bill (price T) xs c=some n) :
    c∈targets := by
  obtain ⟨i,m⟩ := z
  cases a : T i c with
  | none =>
    have r : met xs (absent T c) :=
      (requireLaw _).mpr ⟨_,m,by simp [missAt,price,a]⟩
    rw [missing,p] at r
    contradiction
  | some k => exact h i c k a

#print axioms prefers
end Decide
end Rays
end LiteralTest
end Envelope
