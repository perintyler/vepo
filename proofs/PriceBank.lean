import PriceBracket
namespace Envelope
namespace Pricing
open Copies Cells SignedFace
variable {I : Nat → Prop} {H : Row} {w s u v : Word} {i j n : Nat}

structure Seed where
  label : Nat
  input : Word
  score : Nat
  deriving Repr

structure Book (I : Nat → Prop) (H : Row) (xs : List Seed) : Prop where
  correct : ∀ e ∈ xs, UsesAll I H e.label e.input ∧ Best H e.input e.label e.score
  covers : ∀ x j, Used I H x j → ∃ e ∈ xs, e.label=j

variable {xs : List Seed} {e : Seed}

def retained (xs : List Seed) (s : Word) := xs.filter (fun e => s.all (e.input.contains ·))

theorem retainedLaw : e ∈ retained xs s ↔ e ∈ xs ∧ s ⊆ e.input := by
  simp [retained,List.all_eq_true,List.subset_def]

theorem owner (c : Book I H xs) (z : e ∈ retained xs s) : Present I H s e.label := by
  obtain ⟨m,l⟩ := retainedLaw.mp z
  obtain ⟨⟨o,p,_⟩,_⟩ := c.correct _ m
  exact realized o p l

theorem included (c : Book I H xs) (b : s ≠ []) (p : Present I H s i) :
    ∃ e ∈ retained xs s, e.label=i := by
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil s b
  obtain ⟨e,g,rfl⟩ := c.covers _ _ (p x m)
  exact ⟨e,retainedLaw.mpr ⟨g,fun _ y => (c.correct _ g).1.2.2 _ (p _ y)⟩,rfl⟩

open Winners Guarded
variable {q : Query} {T : Table} {ids ts : Word}

def bank (q : Query) (T : Table) (ids ts : Word) :=
  ts.filterMap fun i => (sample q T ids ts i).map fun w =>
    Seed.mk i w (total T w i)

theorem fromTable (c : Correct q) (h : Valid H I T) (l : Listed I H ids ts) :
    Book I H (bank q T ids ts) := by
  constructor
  · intro e m
    obtain ⟨i,_,z⟩ := List.mem_filterMap.mp m
    obtain ⟨w,f,rfl⟩ := Option.map_eq_some_iff.mp z
    obtain ⟨o,p,g⟩ := returned c h l f
    have y := Residual.rawCost p
    refine ⟨⟨o,p,g⟩,?_⟩
    change Best H w i (total T w i)
    rw [Duel.charge h o p.1 y]
    exact y
  intro x j a
  obtain ⟨w,f⟩ := existsSample c h l a
  obtain ⟨o,p,_⟩ := returned c h l f
  exact ⟨_,List.mem_filterMap.mpr ⟨j,l.covers w o p.1 _ ((pick p.1).mp p).1,
    by rw [f];rfl⟩,rfl⟩

#print axioms fromTable
end Pricing
end Envelope
