import MenuEquivalence
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

abbrev Price := Option Nat

def add : Price → Price → Price
  | some x,some y => some (x+y)
  | _,_ => none

def cheaper : Price → Price → Price
  | some x,some y => some (min x y)
  | none,y => y
  | x,none => x

def exact (z : Price) (P : Nat → Prop) :=
  (∀ n, z=some n → P n) ∧ (∀ n, P n → ∃ k, z=some k ∧ k≤n)

variable {a b : Price} {p q : Nat → Prop}

theorem plus (h : exact a p) (g : exact b q) :
    exact (add a b) (fun k => ∃ x y, p x ∧ q y ∧ k=x+y) := by
  constructor
  · intro k l
    cases a <;> cases b <;> simp [add] at l
    exact ⟨_,_,h.1 _ rfl,g.1 _ rfl,l.symm⟩
  rintro _ ⟨x,y,u,v,rfl⟩
  obtain ⟨j,t,d⟩ := h.2 x u
  obtain ⟨k,s,e⟩ := g.2 y v
  exact ⟨j+k,by rw [t,s];rfl,by omega⟩

theorem leastOf (h : exact a p) (g : exact b q) :
    exact (cheaper a b) (fun k => p k ∨ q k) := by
  constructor
  · intro k l
    have : a=some k ∨ b=some k := by
      cases a <;> cases b <;> simp [cheaper] at * <;> omega
    exact this.imp (h.1 _) (g.1 _)
  rintro k (u|v)
  · obtain ⟨j,f,d⟩ := h.2 k u
    rw [f]
    cases b with
    | none => exact ⟨_,rfl,d⟩
    | some l => exact ⟨min j l,rfl,by omega⟩
  obtain ⟨j,f,d⟩ := g.2 k v
  rw [f]
  cases a with
  | none => exact ⟨_,rfl,d⟩
  | some l => exact ⟨min l j,rfl,by omega⟩

theorem raw (h : Valid H I T) (v : I i) : exact (T i c) (H i c) := by
  constructor
  · intro k r
    have l := (h.reached _ v c).mp (by simp [r])
    have e := h.costed _ v c l
    rw [r] at e
    exact (show k=dist H i c from e).symm ▸ (shortest l).1
  intro k t
  have l : Reach H i c := ⟨k,t⟩
  obtain ⟨j,f⟩ := Option.isSome_iff_exists.mp ((h.reached _ v c).mpr l)
  have e := h.costed _ v c l
  rw [f] at e
  exact ⟨j,f,(show j=dist H i c from e).symm ▸ (shortest l).2 k t⟩

def close (T : Table) : Table := fun i c => if i=c then some 0 else T i c

theorem complete (h : Valid H I T) (v : I i) :
    exact (close T i c) (closed I H i c) := by
  by_cases e : i=c
  · subst c
    exact ⟨fun k r => Or.inr ⟨v,rfl,by simpa [close] using r.symm⟩,
      fun _ _ => ⟨0,by simp [close],Nat.zero_le _⟩⟩
  simpa [exact,closed,close,e,Ne.symm e] using raw (c:=c) h v

#print axioms complete
end Rays
end LiteralTest
end Envelope
