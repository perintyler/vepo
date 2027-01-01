import MetricGraph
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}

abbrev input (ids : Word) (B : Nat) (T : Winners.Table) :=
  Duel.Data.row ids (List.range B) T

theorem dataLaw : input ids B T i j n ↔ Data ids B T i j n := by
  by_cases a : j<B <;> simp [input,Duel.Data.row,Duel.Data.restrict,Data,a]

theorem reduce (h : Metric ids B T)
    (s : Sum (Rewire.row (visible ids) (model ids B L T)) w c n) :
    ∃ d, Sum (input ids B T) w (c%B) d ∧ d≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,s,Nat.le_refl _⟩
  | cons i w ih =>
    obtain ⟨a,b,⟨m,r⟩,u,rfl⟩ := s
    obtain ⟨k,g,v⟩ := ih u
    obtain ⟨d,e,z⟩ := lower h m r
    have p := h.inside _ m
    exact ⟨d+k,⟨_,_,dataLaw.mpr ⟨m,Nat.mod_lt _ (by omega),e⟩,g,rfl⟩,Nat.add_le_add z v⟩

theorem keep (h : Metric ids B T) (t : Limit ids B L T) (s : Sum (input ids B T) w c n) :
    Sum (Rewire.row (visible ids) (model ids B L T)) w c n := by
  induction w generalizing n with
  | nil => exact s
  | cons i w ih =>
    obtain ⟨a,b,r,u,rfl⟩ := s
    have p := dataLaw.mp r
    exact ⟨_,_,⟨p.1,entry h t p⟩,ih u,rfl⟩

theorem same (h : Metric ids B T) (t : Limit ids B L T) :
    Substitutable (visible ids) (input ids B T)
      (Rewire.row (visible ids) (model ids B L T)) := by
  have g : Bound (visible ids) (input ids B T) (pool B L) := by
    refine ⟨(boxed h t).1,fun i j d r => ?_⟩
    have p := dataLaw.mp r
    exact ⟨p.1,Nat.lt_of_lt_of_le p.2.1 (Nat.le_add_right _ _)⟩
  have u : UnitRows (visible ids) (input ids B T) :=
    ⟨fun i m => dataLaw.mpr ⟨m,h.inside i m,h.self i m⟩,fun i j r =>
      h.zero i (dataLaw.mp r).1 j (dataLaw.mp r).2.1 (dataLaw.mp r).2.2⟩
  apply (full g (cut (boxed h t)) u (units _ _)).mpr
  intro w _ _ _ _
  have a : Improves (input ids B T) (Rewire.row (visible ids) (model ids B L T)) w :=
    fun _ _ s => ⟨_,_,keep h t s,by unfold Before;omega⟩
  have b : Improves (Rewire.row (visible ids) (model ids B L T)) (input ids B T) w := by
    intro c n s
    obtain ⟨d,r,v⟩ := reduce h s
    exact ⟨_,_,r,by have := Nat.mod_le c B;unfold Before;omega⟩
  exact ⟨transfer a b,transfer b a⟩

#print axioms same
end Geometry
end Rewire
end Envelope
