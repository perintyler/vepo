import MetricProjection
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}

def Limit (ids : Word) (B L : Nat) (T : Winners.Table) :=
  ∀ i j n, Data ids B T i j n → n≤L

theorem limit (h : Metric ids B T) : ∃ L, Limit ids B L T := by
  have u (x y i j) (a : Data ids B T x y i) (b : Data ids B T x y j) : i=j :=
    Option.some.inj (a.2.2.symm.trans b.2.2)
  obtain ⟨l,p⟩ := finiteBound _ u B
  exact ⟨l,fun i j n t => p i (h.inside i t.1) j t.2.1 n t⟩

theorem boxed (h : Metric ids B T) (t : Limit ids B L T) :
    Box (visible ids) (model ids B L T) (pool B L) := by
  constructor
  · intro i p;exact Nat.lt_of_lt_of_le (h.inside _ p) (Nat.le_add_right _ _)
  intro i j s
  cases s with
  | next v u =>
    exact ⟨slotLt (h.inside _ v) (by omega),slotLt (h.inside _ v) (by omega)⟩
  | exit p =>
    have := t _ _ _ p
    exact ⟨slotLt (h.inside _ p.1) (by omega),Nat.lt_of_lt_of_le p.2.1 (Nat.le_add_right _ _)⟩

theorem entry (h : Metric ids B T) (t : Limit ids B L T) (p : Data ids B T i j n) :
    Route (model ids B L T) i j n := by
  have u := t i j n p
  obtain ⟨m,b,q⟩ := p
  cases n with
  | zero =>
    obtain rfl := h.zero i m j b q
    exact .self _
  | succ n =>
    exact append (spinePath (I:=visible ids) _ _ m (by omega : n≤L))
      (.step (.exit ⟨m,b,q⟩) (.self _))

theorem represents (h : Metric ids B T) (t : Limit ids B L T) :
    Planner.Realizes ids B (model ids B L T) T := by
  intro i m j b n
  have a (d) (r : Route (model ids B L T) i j d) : ∃ k, T i j=some k ∧ k≤d := by
    simpa [Nat.mod_eq_of_lt b] using lower h m r
  constructor
  · intro e
    refine ⟨entry h t ⟨m,b,e⟩,?_⟩
    intro d r
    obtain ⟨k,p,u⟩ := a _ r
    exact (Option.some.inj (p.symm.trans e)) ▸ u
  intro p
  obtain ⟨k,e,u⟩ := a _ p.1
  have z := Nat.le_antisymm u (p.2 _ (entry h t ⟨m,b,e⟩))
  exact z ▸ e

#print axioms represents
end Geometry
end Rewire
end Envelope
