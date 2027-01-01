import Std
namespace CutModel

abbrev Bits := Nat → Bool
abbrev Energy := Bits → Int

inductive Pin where
  | fixed (b : Bool)
  | var (i : Nat)
  | aux (i : Nat)
deriving Repr

structure Arc where
  a : Pin
  b : Pin
  w : Nat
deriving Repr

def side (x h : Bits) : Pin → Bool
  | .fixed b => b
  | .var i => x i
  | .aux i => h i

def fee (a b : Bool) (w : Nat) : Int := if a && !b then w else 0

def cost (x h : Bits) : List Arc → Int
  | [] => 0
  | e::es => fee (side x h e.a) (side x h e.b) e.w + cost x h es

structure Net where
  offset : Int
  arcs : List Arc
deriving Repr

def value (g : Net) (x h : Bits) := g.offset + cost x h g.arcs

def Models (f : Energy) (g : Net) :=
  ∀ x, (∃ h, value g x h=f x) ∧ ∀ h, f x ≤ value g x h

def Cuts (f : Energy) := ∃ g, Models f g

def lo (x y : Bits) : Bits := fun i => x i && y i
def hi (x y : Bits) : Bits := fun i => x i || y i
def Submod (f : Energy) := ∀ x y, f (lo x y)+f (hi x y) ≤ f x + f y

theorem oneArc (a b c d : Bool) (w : Nat) :
    fee (a && c) (b && d) w + fee (a || c) (b || d) w ≤ fee a b w + fee c d w := by
  cases a <;> cases b <;> cases c <;> cases d <;> simp [fee] <;> omega

theorem arcs (x y h k : Bits) (es : List Arc) :
    cost (lo x y) (lo h k) es + cost (hi x y) (hi h k) es ≤ cost x h es + cost y k es := by
  have l (p : Pin) : side (lo x y) (lo h k) p=(side x h p && side y k p) := by
    cases p <;> simp [side,lo]
  have u (p : Pin) : side (hi x y) (hi h k) p=(side x h p || side y k p) := by
    cases p <;> simp [side,hi]
  induction es with
  | nil => simp [cost]
  | cons e es ih =>
    simp only [cost,l,u]
    have := oneArc (side x h e.a) (side x h e.b) (side y k e.a) (side y k e.b) e.w
    omega

theorem necessary {f : Energy} (m : Cuts f) : Submod f := by
  obtain ⟨g,a⟩ := m
  intro x y
  obtain ⟨h,p⟩ := (a x).1
  obtain ⟨k,q⟩ := (a y).1
  have l := (a (lo x y)).2 (lo h k)
  have u := (a (hi x y)).2 (hi h k)
  have := arcs x y h k g.arcs
  unfold value at p q l u
  omega

#print axioms necessary
end CutModel
