import MixZero
namespace Envelope
namespace Edits
open Copies Winners Duel.Data Cells
variable {T U V : Table} {ids ts : Word} {x j : Nat} {k : Nat × Nat} {ds es : List (Nat × Nat)}

abbrev Cell := Nat × Nat
def InBox (ids ts : Word) (c : Cell) := c.1 ∈ ids ∧ c.2 ∈ ts
def get (T : Table) (c : Cell) := T c.1 c.2

def Same (ids ts : Word) (T U : Table) :=
  Substitutable (visible ids) (row ids ts T) (row ids ts U)

def Mark (ids ts : Word) (T : Table) (c : Cell) :=
  Used (visible ids) (row ids ts T) c.1 c.2

def Stable (ids ts : Word) (T U : Table) :=
  ∀ c, Mark ids ts T c → get T c = get U c

def PathsAt (ids ts : Word) (T U : Table) :=
  Leaves.ReachEq (visible ids) (row ids ts T) (row ids ts U)

theorem law : Same ids ts T U ↔ PathsAt ids ts T U ∧
    Pure (visible ids) (row ids ts T) (row ids ts U) :=
  Duel.history (Duel.Data.bounded (.inl rfl)) (Duel.Data.bounded (.inr rfl))

theorem refl (ids ts T) : Same ids ts T T :=
  law.mpr ⟨fun _ _ _ _ => Iff.rfl,fun _ _ _ _ _ => Iff.rfl⟩

theorem symm (a : Same ids ts T U) : Same ids ts U T := by
  obtain ⟨h,g⟩ := law.mp a
  exact law.mpr ⟨fun _ _ i j => (h _ _ i j).symm,fun _ o l x n => (g _ o l x n).symm⟩

theorem trans (a : Same ids ts T U) (b : Same ids ts U V) : Same ids ts T V := by
  obtain ⟨h,g⟩ := law.mp a
  obtain ⟨r,s⟩ := law.mp b
  exact law.mpr ⟨fun _ _ i j => (h _ _ i j).trans (r _ _ i j),
    fun _ o l x n => (g _ o l x n).trans (s _ o l x n)⟩

theorem marked (a : Same ids ts T U) : Mark ids ts T k ↔ Mark ids ts U k :=
  invariant (law.mp a).2

theorem value (m : Mark ids ts T k) :
    InBox ids ts k ∧ get T k = some (dist (row ids ts T) k.1 k.2) := by
  obtain ⟨t,e⟩ := (shortest (reached m)).1
  simp [Duel.Data.restrict] at e
  exact ⟨⟨t,e.1⟩,e.2⟩

theorem stableLaw (a : Same ids ts T U) :
    Stable ids ts T U ↔ Mixture.Rigid (visible ids) (row ids ts T) (row ids ts U) := by
  constructor
  · intro h x j u
    have v : Mark ids ts T (x,j) := u
    have e := h _ v
    rw [(value v).2,(value ((marked a).mp v)).2] at e
    exact Option.some.inj e
  intro h k m
  rw [(value m).2,(value ((marked a).mp m)).2,h _ _ m]

def Later (a b : Option Nat) :=
  ∀ n, b = some n → ∃ m, a = some m ∧ m≤n

def Slows (ids ts : Word) (T U : Table) :=
  ∀ c, InBox ids ts c → Later (get T c) (get U c)

theorem delays (a : Slows ids ts T U) :
    Delay (visible ids) (row ids ts T) (row ids ts U) := by
  rintro x _ j n ⟨o,m⟩
  simp [Duel.Data.restrict] at m
  obtain ⟨i,e,h⟩ := a (x,j) ⟨o,m.1⟩ _ m.2
  exact ⟨i,⟨o,by simpa [Duel.Data.restrict,m.1,get] using e⟩,h⟩

theorem slowLaw (d : Slows ids ts T U) :
    Same ids ts T U ↔ PathsAt ids ts T U ∧ Stable ids ts T U := by
  rw [law,Cells.exact (delays d)]
  have f : Fixed (visible ids) (row ids ts T) (row ids ts U) ↔ Stable ids ts T U := by
    constructor
    · intro v c m
      have e := (v _ _ m).2
      rw [(value m).2]
      simpa [Duel.Data.restrict,(value m).1.2,get] using e.symm
    intro v x i m
    have z : Mark ids ts T (x,i) := m
    have e := (v _ z).symm.trans (value z).2
    have f : i ∈ ts := (value z).1.2
    exact ⟨(value z).1.1,by simpa [Duel.Data.restrict,f,get] using e⟩
  rw [f]

#print axioms slowLaw
end Edits
end Envelope
