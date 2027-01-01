import CopyCheck
namespace CutModel
namespace Transport
open Allocation

structure Ticket where
  i : Nat
  j : Nat
  n : Nat
deriving Repr

def debit (s : Volume) (i : Nat) (a : Int) : Volume :=
  fun k => if k=i then s k-a else s k

def split : List Ticket → Volume → Volume → Prop
  | [],s,t => ∀ i, 0≤s i ∧ 0≤t i
  | e::es,s,t => ∃ a : Int, 0≤a ∧ a≤e.n ∧
      split es (debit s e.i a) (debit t e.j (e.n-a))

def part (b : Bool) (n : Int) : Int := if b then n else 0

def mass (s : Volume) (x : Bits) : List Nat → Int
  | [] => 0
  | i::is => part (x i) (s i)+mass s x is

def forced (x y : Bits) : List Ticket → Int
  | [] => 0
  | e::es => part (x e.i && y e.j) e.n+forced x y es

def slack (vs : List Nat) (es : List Ticket) (s t : Volume) (x y : Bits) :=
  mass s x vs+mass t y vs-forced x y es

def hall (vs : List Nat) (es : List Ticket) (s t : Volume) :=
  ∀ x y, 0≤slack vs es s t x y

theorem modular (s : Volume) (x u : Bits) (vs : List Nat) :
    mass s (hi x u) vs+mass s (lo x u) vs=mass s x vs+mass s u vs := by
  induction vs with
  | nil => rfl
  | cons i is ih =>
    have h : part (hi x u i) (s i)+part (lo x u i) (s i)=part (x i) (s i)+part (u i) (s i) := by
      unfold hi lo;cases x i <;> cases u i <;> simp [part]
    simp only [mass]
    omega

theorem super (es : List Ticket) (x y u v : Bits) :
    forced x y es+forced u v es≤forced (hi x u) (hi y v) es+forced (lo x u) (lo y v) es := by
  induction es with
  | nil => exact Int.le_refl _
  | cons e es ih =>
    have h (a b c d : Bool) : part (a && b) e.n+part (c && d) e.n≤
        part ((a||c) && (b||d)) e.n+part ((a&&c) && (b&&d)) e.n := by
      cases a <;> cases b <;> cases c <;> cases d <;> simp [part] <;> omega
    have := h (x e.i) (y e.j) (u e.i) (v e.j)
    simp only [forced,hi,lo] at *
    omega

theorem uncross (vs : List Nat) (es : List Ticket) (s t : Volume) (x y u v : Bits) :
    slack vs es s t (hi x u) (hi y v)+slack vs es s t (lo x u) (lo y v)≤
      slack vs es s t x y+slack vs es s t u v := by
  have a := modular s x u vs
  have b := modular t y v vs
  have c := super es x y u v
  unfold slack
  omega

#print axioms uncross
end Transport
end CutModel
