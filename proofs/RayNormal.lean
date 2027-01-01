import RayToken
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

def normal : Item → Token
  | .old i => .old i
  | .site a b =>
    if a.extra≤b.extra then .pair a.i b.i (b.extra-a.extra)
    else .pair b.i a.i (a.extra-b.extra)

def discount : Item → Nat
  | .old _ => 0
  | .site a b => min a.extra b.extra

theorem normalize (T : Table) (t : Item) :
    quote T t c=add (some (discount t)) (price T (normal t) c) := by
  cases t with
  | old i => exact (zero _).symm
  | site a b =>
    simp only [normal,discount]
    split <;> simp only [price,quote,leg] <;>
      cases close T a.i c <;> cases close T b.i c <;> simp [cheaper,add] <;> omega

theorem sumMove (a b : Price) (n m : Nat) :
    add (add (some n) a) (add (some m) b)=add (some (n+m)) (add a b) := by
  rw [assoc,left a,← assoc]
  rfl

theorem normalizeAll (T : Table) (ts : List Item) :
    first (bill (quote T) ts) c ↔ first (bill (price T) (ts.map normal)) c := by
  have e (j : Nat) : bill (quote T) ts j=
      add (some (ts.map discount).sum) (bill (price T) (ts.map normal) j) := by
    induction ts with
    | nil => rfl
    | cons t ts ih =>
      rw [bill,normalize,ih,sumMove,List.map_cons,List.sum_cons,List.map_cons,bill]
  rw [show bill (quote T) ts=_ from funext e,firstAdd]

def basic (I : Nat → Prop) : Token → Prop
  | .old i => I i
  | .pair i j _ => I i ∧ I j
  | .tick _ => False

def hasOld (xs : List Token) := ∃ i, Token.old i∈xs

def plain (I : Nat → Prop) (xs : List Token) := ∀ t∈xs, basic I t

def basicTest (I : Nat → Prop) (T U : Table) :=
  ∀ xs, plain I xs → hasOld xs → 2≤xs.length →
    ∀ c, first (bill (price T) xs) c ↔ first (bill (price U) xs) c

theorem plainMap (v : ok I ts) : plain I (ts.map normal) := by
  intro t m
  obtain ⟨a,b,rfl⟩ := List.mem_map.mp m
  have k := v _ b
  cases a with
  | old i => exact k
  | site a b =>
    simp only [normal]
    split
    · exact k
    exact ⟨k.2,k.1⟩

end Rays
end LiteralTest
end Envelope
