import FloodPool
namespace Envelope
namespace SearchWidth
open Edits Atomic Capping Duel.Data Winners Guarded
variable {ids ts : Word} {T U V R : Table} {j k B : Nat} {q : Query}

def close (ids ts : Word) (k : Nat) (T U : Table) :=
  decide (hamming ids ts T U ≤ k)

def found (q : Query) (ids ts : Word) (B k j : Nat) (T : Table) :=
  Flood.run (close ids ts k) T (pool q ids ts B j T)

def Seen (q : Query) (ids ts : Word) (B k j : Nat) (T U : Table) :=
  ∃ V ∈ found q ids ts B k j T, Agree ids ts U V

theorem sound (c : Guarded.Correct q) (h : Seen q ids ts B k j T U) :
    Linked ids ts k T U := by
  obtain ⟨V,f,e⟩ := h
  have a : ∀ X ∈ found q ids ts B k j T, Linked ids ts k T X := by
    apply Flood.invariant
    · intro x m
      obtain rfl := List.mem_singleton.mp m
      exact .base (fun _ _ => rfl)
    intro y m x p l
    exact .join p (.step (Edits.trans (Edits.symm (endpoints p)) (accepted c m))
      (of_decide_eq_true l) (fun _ _ => trivial))
  exact .join (a V f) (.base (fun _ m => (e _ m).symm))

theorem start (q ids ts B k j T) :
    Seen q ids ts B k j T (Atomic.select T T [j]) := by
  exact ⟨T,(Flood.complete (Nat.le_refl _)).1 (List.mem_singleton_self _),
    fun _ _ => by simp [Edits.get,Atomic.select]⟩

theorem shift {X Y : Table} (a : Agree ids ts T X) (b : Agree ids ts U Y) :
    hamming ids ts X Y ≤ hamming ids ts T U := by
  apply (distinct _).length_le_of_subset
  intro c v
  obtain ⟨g,r⟩ := diffLaw.mp v
  exact diffLaw.mpr ⟨g,by rw [a _ g,b _ g];exact r⟩

theorem across (c : Guarded.Correct q) (m : j ∈ ts)
    (w : Inside ids ts k B U V) (a : Edits.Same ids ts T U)
    (h : Seen q ids ts B k j T (Atomic.select T U [j])) :
    Seen q ids ts B k j T (Atomic.select T V [j]) := by
  induction w with
  | join r _ f g => exact g (Edits.trans a (endpoints (forget r))) (f a h)
  | @edge U V _ b z l =>
    obtain ⟨X,f,e⟩ := h
    obtain ⟨Y,u,r⟩ := covers c m b (Edits.trans a z)
    have lim : hamming ids ts (Atomic.select T U [j]) (Atomic.select T V [j]) ≤
        hamming ids ts U V := (distinct _).length_le_of_subset (fun _ d => (restrictDiff d).1)
    exact ⟨Y,(Flood.complete (Nat.le_refl _)).2 Y u X f
      (decide_eq_true (Nat.le_trans (shift e r) (Nat.le_trans lim l))),r⟩

#print axioms sound
#print axioms across
end SearchWidth
end Envelope
