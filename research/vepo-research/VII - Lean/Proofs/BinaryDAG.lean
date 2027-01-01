import BinaryLaw
namespace Envelope
namespace Binary
open Copies Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word} {i j x n p q d B : Nat}

variable {b : Bool} {c : Nat}

def cell (p d x j : Nat) (b : Bool) (n : Nat) : Prop :=
  (j=d ∧ b=true ∧ n=if x<p then 2 else 1) ∨
  (j<d ∧ (j<p → x≠j) ∧ n=if x=j then 2 else 1)

theorem bounds (t : cell p d x j b n) : j ≤ d ∧ 1 ≤ n ∧ n ≤ 2 := by
  unfold cell at t;grind

def table (p d : Nat) (b : Bool) : Row := fun x c n =>
  x<d ∧ ((x=c ∧ n=0) ∨ (c=2*d+1+x ∧ n=1) ∨
    ∃ j, c=d+j ∧ cell p d x j b n)

inductive Arc (p d : Nat) (b : Bool) : Nat → Nat → Prop
  | privateEdge {x : Nat} : x<d → Arc p d b x (2*d+1+x)
  | direct {x j : Nat} : x<d → cell p d x j b 1 → Arc p d b x (d+j)
  | via {x j : Nat} : x<d → cell p d x j b 2 → Arc p d b (2*d+1+x) (d+j)

def level (d x : Nat) := if x<d then 0 else if 2*d<x then 1 else 2

theorem order (e : Arc p d b x c) :
    x < 3*d+1 ∧ c < 3*d+1 ∧ level d x < level d c := by
  unfold level
  cases e with
  | privateEdge _ => grind
  | direct _ t => have := bounds t;grind
  | via _ t => have := bounds t;grind

inductive Route (p d : Nat) (b : Bool) (x : Nat) : Nat → Nat → Prop
  | self : Route p d b x x 0
  | next {y z n : Nat} : Route p d b x y n → Arc p d b y z → Route p d b x z (n+1)

theorem fromInput (t : table p d b x c n) (a : c<d) : x=c ∧ n=0 := by
  rcases t with ⟨_,h|⟨_,_⟩|⟨_,_,_⟩⟩
  · exact h
  · omega
  omega

theorem fromPrivate (t : table p d b x (2*d+1+i) n) : x=i ∧ n=1 := by
  rcases t with ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_,h⟩⟩
  · omega
  · omega
  have := bounds h
  omega

theorem routes : table p d b x c n ↔ x<d ∧ Route p d b x c n := by
  constructor
  · rintro ⟨f,⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨j,rfl,t⟩⟩
    · exact ⟨f,.self⟩
    · exact ⟨f,.next .self (.privateEdge f)⟩
    have := bounds t
    rcases (show n=1 ∨ n=2 by omega) with rfl|rfl
    · exact ⟨f,.next .self (.direct f t)⟩
    exact ⟨f,.next (.next .self (.privateEdge f)) (.via f t)⟩
  rintro ⟨a,h⟩
  induction h with
  | self => exact ⟨a,.inl ⟨rfl,rfl⟩⟩
  | next _ e ih =>
    cases e with
    | privateEdge f =>
      obtain ⟨rfl,rfl⟩ := fromInput ih f
      exact ⟨a,.inr (.inl ⟨rfl,rfl⟩)⟩
    | direct f t =>
      obtain ⟨rfl,rfl⟩ := fromInput ih f
      exact ⟨a,.inr (.inr ⟨_,rfl,t⟩)⟩
    | via _ t =>
      obtain ⟨rfl,rfl⟩ := fromPrivate ih
      exact ⟨a,.inr (.inr ⟨_,rfl,t⟩)⟩

theorem bounded (p d b) : Bound (· < d) (table p d b) (3*d+1) := by
  refine ⟨fun _ m => by omega,fun x c n t => ⟨t.1,?_⟩⟩
  rcases t with ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_,h⟩⟩
  · omega
  · omega
  have := bounds h
  omega

theorem flat (p d b) : Flat (· < d) (table p d b) := by
  refine ⟨⟨fun _ a => ⟨a,.inl ⟨rfl,rfl⟩⟩,?_⟩,?_,?_⟩
  · rintro x c ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_,h⟩⟩
    · omega
    · omega
    have := bounds h
    omega
  · rintro x y _ a ⟨n,t⟩
    exact (fromInput t a).1
  intro x c _ t
  rcases (shortest t).1 with ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_,h⟩⟩
  · omega
  · omega
  exact (bounds h).2.2

theorem deletion (p d : Nat) : table p d false = retain (· ≠ 2*d) (table p d true) := by
  funext x c n
  apply propext
  change table p d false x c n ↔ c ≠ 2*d ∧ table p d true x c n
  unfold table cell
  constructor
  · rintro ⟨h,⟨_,_⟩|⟨_,_⟩|⟨j,rfl,(⟨_,e,_⟩|⟨a,t,u⟩)⟩⟩
    · grind
    · grind
    · contradiction
    exact ⟨by omega,h,.inr (.inr ⟨j,rfl,.inr ⟨a,t,u⟩⟩)⟩
  rintro ⟨z,h,k|k|⟨j,rfl,(⟨_,_,_⟩|⟨a,t,u⟩)⟩⟩
  · exact ⟨h,.inl k⟩
  · exact ⟨h,.inr (.inl k)⟩
  · omega
  exact ⟨h,.inr (.inr ⟨j,rfl,.inr ⟨a,t,u⟩⟩)⟩

#print axioms routes
#print axioms flat

end Binary
end Envelope
