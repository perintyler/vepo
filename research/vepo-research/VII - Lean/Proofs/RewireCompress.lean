import RewireTable
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}

abbrev data (ids : Word) (B : Nat) (f : Nat → Word) :=
  Duel.Data.row ids (List.range B) (table B f)
abbrev walks (ids : Word) (f : Nat → Word) := Rewire.row (visible ids) (arcs f)

theorem rowLaw (h : Box (visible ids) (arcs f) B) :
    data ids B f i j d ↔ visible ids i ∧ Near (arcs f) i j d := by
  change (visible ids i ∧ Duel.Data.restrict _ _ _ _ = some d) ↔ _
  apply and_congr_right
  intro p
  by_cases z : j∈List.range B
  · simp only [Duel.Data.restrict,z,ite_true]
    exact tableLaw h (h.1 i p)
  simp only [Duel.Data.restrict,z,ite_false,reduceCtorEq,false_iff]
  exact fun t => z (List.mem_range.mpr (inBox h t.1 (h.1 _ p)))

theorem unit (h : Box (visible ids) (arcs f) B) : UnitRows (visible ids) (data ids B f) := by
  constructor
  · intro i p
    exact (rowLaw h).mpr ⟨p,.self _,fun _ _ => Nat.zero_le _⟩
  intro i j p
  have r := ((rowLaw h).mp p).2.1
  cases r
  rfl

theorem compress (h : Box (visible ids) (arcs f) B) :
    Pure (visible ids) (walks ids f) (data ids B f) := by
  intro w v0 l0 _ _
  clear v0 l0
  have a : Improves (walks ids f) (data ids B f) w := by
    intro c n r
    have aux (w : Word) (k : Nat) (s : Sum (walks ids f) w c k) :
        ∃ d, Sum (data ids B f) w c d ∧ d≤k := by
      induction w generalizing k with
      | nil => exact ⟨k,s,Nat.le_refl _⟩
      | cons x w ih =>
        obtain ⟨i,j,⟨v,t⟩,u,rfl⟩ := s
        obtain ⟨d,g,e⟩ := ih j u
        obtain ⟨b,q⟩ := nearest t
        exact ⟨_,⟨_,_,(rowLaw h).mpr ⟨v,q⟩,g,rfl⟩,Nat.add_le_add (q.2 _ t) e⟩
    obtain ⟨d,s,e⟩ := aux w n r
    exact ⟨_,_,s,by unfold Before;omega⟩
  have b : Improves (data ids B f) (walks ids f) w := by
    intro c n r
    refine ⟨c,n,?_,by unfold Before;omega⟩
    clear a
    induction w generalizing n with
    | nil => exact r
    | cons x w ih =>
      obtain ⟨i,j,t,u,rfl⟩ := r
      obtain ⟨v,z⟩ := (rowLaw h).mp t
      exact ⟨_,_,⟨v,z.1⟩,ih _ u,rfl⟩
  exact ⟨transfer a b,transfer b a⟩

#print axioms compress
end Planner
end Rewire
end Envelope
