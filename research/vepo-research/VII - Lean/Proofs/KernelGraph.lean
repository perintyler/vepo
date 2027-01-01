import BinarySharp
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

abbrev Matrix := Nat → Nat → Int
variable {A : Matrix} {b : Bool}

def Ternary (A : Matrix) (m d : Nat) :=
  ∀ i, i<m → ∀ x, x<d → -1 ≤ A i x ∧ A i x ≤ 1

def fee (A : Matrix) (x j : Nat) :=
  if j=0 then 2 else
    let a := A ((j-1)/2) x
    let v := if j%2=1 then a else -a
    if v<0 then 1 else if v=0 then 2 else 3

theorem range (A : Matrix) (x j : Nat) : 1 ≤ fee A x j ∧ fee A x j ≤ 3 := by
  unfold fee;grind

def hub (d m x : Nat) := d+2*m+1+x
def top (d m x : Nat) := d+hub d m x
def roof (d m : Nat) := 3*d+2*m+1

def allowed (m : Nat) (b : Bool) (j : Nat) := j ≤ 2*m ∧ (j≠0 ∨ b=true)

def row (A : Matrix) (d m : Nat) (b : Bool) : Row := fun x c n =>
  x<d ∧ ((c=x ∧ n=0) ∨ (c=hub d m x ∧ n=1) ∨ (c=top d m x ∧ n=2) ∨
    ∃ j, allowed m b j ∧ c=d+j ∧ n=fee A x j)

inductive Arc (A : Matrix) (d m : Nat) (b : Bool) : Nat → Nat → Prop
  | one {x : Nat} : x<d → Arc A d m b x (hub d m x)
  | two {x : Nat} : x<d → Arc A d m b (hub d m x) (top d m x)
  | cheap {x j : Nat} : x<d → allowed m b j → fee A x j=1 → Arc A d m b x (d+j)
  | normal {x j : Nat} : x<d → allowed m b j → fee A x j=2 → Arc A d m b (hub d m x) (d+j)
  | dear {x j : Nat} : x<d → allowed m b j → fee A x j=3 → Arc A d m b (top d m x) (d+j)

def grade (d m c : Nat) := if d≤c ∧ c≤d+2*m then roof d m else c

theorem ranked (e : Arc A d m b x y) :
    x < roof d m ∧ y < roof d m ∧ grade d m x < grade d m y := by
  unfold grade roof
  cases e <;> simp only [top,hub,allowed] at * <;> grind

inductive Route (A : Matrix) (d m : Nat) (b : Bool) (x : Nat) : Nat → Nat → Prop
  | start : Route A d m b x x 0
  | step {y z k : Nat} : Route A d m b x y k → Arc A d m b y z → Route A d m b x z (k+1)

theorem leave (a : x<d) (p : Route A d m b x c n) : row A d m b x c n := by
  induction p with
  | start => exact ⟨a,.inl ⟨rfl,rfl⟩⟩
  | step _ e ih =>
    cases e <;> simp only [row,top,hub,allowed] at * <;> grind

theorem paths : row A d m b x c n ↔ x<d ∧ Route A d m b x c n := by
  refine ⟨fun t => ⟨t.1,?_⟩,fun t => leave t.1 t.2⟩
  rcases t with ⟨a,⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨j,h,rfl,rfl⟩⟩
  · exact .start
  · exact .step .start (.one a)
  · exact .step (.step .start (.one a)) (.two a)
  have := range A x j
  rcases (show fee A x j=1 ∨ fee A x j=2 ∨ fee A x j=3 by omega) with f|f|f
  · rw [f];exact .step .start (.cheap a h f)
  · rw [f];exact .step (.step .start (.one a)) (.normal a h f)
  rw [f];exact .step (.step (.step .start (.one a)) (.two a)) (.dear a h f)

#print axioms paths
#print axioms ranked

end Kernel
end Envelope
