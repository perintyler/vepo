import CyclicSeats
namespace Windows
open Obstructions Resident

variable {Q : Type} {D : Q → Q → Prop} {A : Q → Nat → Prop}
  {k : Nat} {e : Mask}

def success (D : Q → Q → Prop) (A : Q → Nat → Prop) (k : Nat) : System :=
  fun e => ∃ t, Plan D (erase A e) k t

theorem stable : Local (success D A k) k := by
  rintro e f sub ⟨t,o,v⟩
  exact ⟨t,o,fun q => ⟨(v q).1,(v q).2.1,mt (sub _ (v q).1) (v q).2.2⟩⟩

def window (A : Q → Nat → Prop) (k : Nat) (p q : Q) : Mask := fun i =>
  i < k ∧ (∃ a, a ≤ i ∧ A p a) ∧ ∃ b, i ≤ b ∧ b < k ∧ A q b

theorem span (p q : Q) : Interval k (window A k p q) := by
  rintro i j l ij jl lk ⟨_,⟨a,h,m⟩,_⟩ ⟨_,_,b,y,r,n⟩
  exact ⟨by omega,⟨a,by omega,m⟩,b,by omega,r,n⟩

theorem needed (h : success D A k e) :
    ∀ p q, D p q → ∃ i, window A k p q i ∧ ¬ e i := by
  obtain ⟨t,o,v⟩ := h
  exact fun p q d => ⟨t p,⟨(v p).1,⟨_,Nat.le_refl _,(v p).2.1⟩,
    t q,o p q d,(v q).1,(v q).2.1⟩,(v p).2.2⟩

def Available (D : Q → Q → Prop) (A : Q → Nat → Prop) (k : Nat) (e : Mask) (q : Q)
    (i : Nat) := i < k ∧ ¬ e i ∧ ∀ p, D p q → ∃ a, a ≤ i ∧ A p a

theorem hit (o : Order D) (ints : ∀ q, Interval k (A q)) :
    success D A k e ↔ ∀ p q, D p q → ∃ i, window A k p q i ∧ ¬ e i := by
  refine ⟨needed,fun all => ?_⟩
  have latest (q : Q) : ∃ i, Available D A k e q i ∧ ∃ b, i ≤ b ∧ b < k ∧ A q b := by
    let P := fun i => ∃ p, D p q ∧ window A k p q i ∧ ¬ e i
    obtain ⟨u,m,n⟩ := all q q (o.1 q)
    obtain ⟨i,⟨_,p,_,g,b⟩,hi⟩ := greatestNat (P:=P) (n:=k)
      ⟨u,Nat.le_of_lt m.1,q,o.1 q,m,n⟩
    refine ⟨i,⟨g.1,b,?_⟩,g.2.2⟩
    intro r d
    obtain ⟨j,w,y⟩ := all r q d
    obtain ⟨a,l,z⟩ := w.2.1
    have := hi j (Nat.le_of_lt w.1) ⟨r,d,w,y⟩
    exact ⟨a,by omega,z⟩
  have best (q : Q) : ∃ i, Available D A k e q i ∧
      ∀ j, Available D A k e q j → i ≤ j := by
    obtain ⟨i,y,_⟩ := latest q
    exact leastNat y
  let t q := Classical.choose (best q)
  have r (q : Q) : Available D A k e q (t q) := (Classical.choose_spec (best q)).1
  have f (q : Q) : ∀ j, Available D A k e q j → t q ≤ j :=
    (Classical.choose_spec (best q)).2
  refine ⟨t,fun p q d => f p _ ⟨(r q).1,(r q).2.1,
    fun u h => (r q).2.2 u (o.2 _ _ _ h d)⟩,fun q => ⟨(r q).1,?_,(r q).2.1⟩⟩
  obtain ⟨a,l,v⟩ := (r q).2.2 q (o.1 q)
  obtain ⟨i,m,z,h,u,w⟩ := latest q
  have le := f q i m
  exact ints q a _ z l (by omega) u v w

#print axioms hit
end Windows
