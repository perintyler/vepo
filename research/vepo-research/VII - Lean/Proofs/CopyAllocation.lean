import CopyQuota
namespace CutModel
namespace Allocation
open Copies

structure Lot where
  i : Nat
  j : Nat
  n : Nat
  w : Int
deriving Repr

abbrev Volume := Nat → Int

def low (e : Lot) := max (-2*e.n : Int) (e.w-2*e.n)
def high (e : Lot) := min (2*e.n : Int) (e.w+2*e.n)
def size (e : Lot) := high e-low e
def supply (e : Lot) := max 0 (size e-3*e.n)
def good (e : Lot) := e.i≠e.j ∧ -3*(e.n : Int)≤e.w ∧ e.w≤e.n

def amount (e : Lot) (x y : Int) (i : Nat) : Int :=
  if i=e.i then x else if i=e.j then y else 0

def aggregate (f : Lot → Int) : List Lot → Volume
  | [] => fun _ => 0
  | e::es => fun i => amount e (f e) (f e) i+aggregate f es i

def pay (v : Volume) (e : Lot) (x y : Int) : Volume := fun i => v i-amount e x y i

def plan : List Lot → Volume → Prop
  | [],v => ∀ i, v i=0
  | e::es,v => ∃ x y, fits e.n x y e.w ∧ plan es (pay v e x y)

def route : List Lot → Volume → Volume → Prop
  | [],s,t => ∀ i, 0≤s i ∧ 0≤t i
  | e::es,s,t => ∃ a b, 0≤a ∧ a≤supply e ∧ 0≤b ∧ b≤supply e ∧
      route es (pay s e a b) (pay t e (supply e-b) (supply e-a))

theorem space (e : Lot) (h : good e) : 0≤supply e ∧ 2*supply e≤size e := by
  simp only [good,supply,size,low,high] at *
  omega

theorem localLaw (e : Lot) (x y : Int) (h : good e) :
    fits e.n x y e.w ↔ low e≤x ∧ x≤high e ∧ low e≤y ∧ y≤high e ∧
      x-y≤3*e.n ∧ y-x≤3*e.n := by
  simp only [good,fits,band,low,high] at *
  omega

theorem send (e : Lot) (x y : Int) (h : good e) (p : fits e.n x y e.w) :
    ∃ a b, 0≤a ∧ a≤supply e ∧ 0≤b ∧ b≤supply e ∧
      a≤x-low e ∧ b≤y-low e ∧ supply e-b≤high e-x ∧ supply e-a≤high e-y := by
  rw [localLaw _ _ _ h] at p
  refine ⟨min (supply e) (x-low e),min (supply e) (y-low e),?_⟩
  unfold supply size
  omega

#print axioms send
end Allocation
end CutModel
