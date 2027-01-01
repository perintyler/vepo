import RayPrice
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

def leg (T : Table) (a : Arm) (c : Nat) := add (some (a.extra+1)) (close T a.i c)
def quote (T : Table) : Item → Nat → Price
  | .old i => T i
  | .site a b => fun c => cheaper (leg T a c) (leg T b c)

def bill {α : Type} (f : α → Nat → Price) : List α → Nat → Price
  | [],_ => some 0
  | t::xs,c => add (f t c) (bill f xs c)

def first (s : Nat → Price) (c : Nat) :=
  ∃ n, s c=some n ∧ ∀ d m, s d=some m → Before n c m d

theorem legLaw (h : Valid H I T) {a : Arm} (v : I a.i) :
    exact (leg T a c) (route I H a c) := by
  have r : exact (some (a.extra+1)) (fun n => n=a.extra+1) := by
    simp [exact]
  have e := plus r (complete (c:=c) h v)
  unfold leg
  rw [show route I H a c=(fun n => ∃ x y, x=a.extra+1 ∧ closed I H a.i c y ∧ n=x+y) by
    funext n;simp [route]]
  exact e

theorem quoteLaw (h : Valid H I T) {t : Item} (v : valid I t) :
    exact (quote T t c) (fare I H t c) := by
  cases t with
  | old i => exact raw h v
  | site a b => exact leastOf (legLaw h v.1) (legLaw h v.2)

theorem billLaw (h : Valid H I T) (v : ok I ts) :
    exact (bill (quote T) ts c) (total I H ts c) := by
  induction ts with
  | nil => simp [bill,exact,Menus.total]
  | cons t ts ih =>
    exact plus (quoteLaw h (v t (by simp))) (ih (fun _ m => v _ (by simp [m])))

theorem winLaw (h : Valid H I T) (v : ok I ts) :
    win I H ts c ↔ 2≤ts.length ∧ first (bill (quote T) ts) c := by
  apply and_congr_right
  intro _
  constructor
  · rintro ⟨n,t,u⟩
    obtain ⟨j,e,g⟩ := (billLaw h v).2 n t
    refine ⟨_,e,?_⟩
    intro d m p
    have := u d m ((billLaw h v).1 m p)
    unfold Before at *
    omega
  rintro ⟨n,t,u⟩
  refine ⟨n,(billLaw h v).1 n t,?_⟩
  intro d m p
  obtain ⟨j,e,g⟩ := (billLaw h v).2 m p
  have := u _ _ e
  unfold Before at *
  omega

#print axioms winLaw
end Rays
end LiteralTest
end Envelope
