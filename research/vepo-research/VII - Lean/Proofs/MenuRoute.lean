import LiteralParts
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves
variable {I : Nat → Prop} {E : Extension} {H G : Row} {x c n : Nat} {w : Word}

structure Arm where
  i : Nat
  extra : Nat

inductive Item where
  | old (i : Nat)
  | site (a b : Arm)

def valid (I : Nat → Prop) : Item → Prop
  | .old i => I i
  | .site a b => I a.i ∧ I b.i

def route (I : Nat → Prop) (H : Row) (a : Arm) (c n : Nat) :=
  ∃ k, closed I H a.i c k ∧ n=a.extra+1+k

def fare (I : Nat → Prop) (H : Row) : Item → Nat → Nat → Prop
  | .old i => H i
  | .site a b => fun c n => route I H a c n ∨ route I H b c n

def total (I : Nat → Prop) (H : Row) : List Item → Nat → Nat → Prop
  | [],_,n => n=0
  | t::ts,c,n => ∃ a b, fare I H t c a ∧ total I H ts c b ∧ n=a+b

def win (I : Nat → Prop) (H : Row) (ts : List Item) (c : Nat) :=
  2 ≤ ts.length ∧ ∃ n, total I H ts c n ∧ ∀ d m, total I H ts d m → Before n c m d

def mixed (ts : List Item) := ∃ i, Item.old i ∈ ts
def ok (I : Nat → Prop) (ts : List Item) := ∀ t∈ts, valid I t

def agree (I : Nat → Prop) (H G : Row) :=
  ∀ ts, ok I ts → mixed ts → ∀ c, win I H ts c ↔ win I G ts c

theorem hit (z : ∃ i∈w, I i) (s : Separate I H E)
    (t : Sum (Literal I E H) w c n) : ¬E.fresh c := by
  induction w generalizing n with
  | nil => simp at z
  | cons x xs ih =>
    obtain ⟨u,v,a,b,_⟩ := t
    obtain ⟨i,m,p⟩ := z
    rcases List.mem_cons.mp m with rfl|q
    · exact (s.2 _ _ _ ((original s p).mp a)).2
    exact ih ⟨i,q,p⟩ b

theorem one (s : Separate I H E) (f : E.fresh x) (u : ¬E.fresh c)
    (t : Literal I E H x c n) :
    ∃ a : Arm, I a.i ∧ route I H a c n ∧ Entry I E x a.i (a.extra+1) := by
  obtain ⟨i,r,k,h,b,p,v⟩ := splitPath (separated s) u (lift t)
  cases r with
  | zero => cases b;exact False.elim (s.1 _ h f)
  | succ r => exact ⟨⟨i,r⟩,h,⟨k,p,v⟩,b⟩

theorem back {a : Arm} (f : E.fresh x) (e : Entry I E x a.i (a.extra+1))
    (p : route I H a c n) : Literal I E H x c n := by
  obtain ⟨k,h,rfl⟩ := p
  exact (fresh f).mpr (glue e h)

end Menus
end LiteralTest
end Envelope
