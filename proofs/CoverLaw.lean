import CoverOff
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

theorem missing (z : ¬∃ u, Trial Q u ∧ ∃ f, Ratio (u.map f) w) :
    Agree Q (members w) (menu w true) (menu w false) := by
  intro v t
  by_cases m : Mixed v
  · refine sound m ⟨reaches w,?_⟩
    intro u e d f o
    exact off (fun _ h => o _ h) (fun r => z ⟨u,⟨d,v,t,e⟩,f,r⟩)
  exact (alone (bounds w true) (bounds w false) m).mpr (units (unit ..) (unit ..))

theorem necessary (a : Dominates UnitRows Q P) : Covers Q P := by
  intro w o
  apply Classical.byContradiction
  intro z
  have h := bounds w true
  have g := bounds w false
  have b := a (members w) _ _ _ h g (unit ..) (unit ..) (missing z)
  have d := (extracted h g b o).2 id (by simp [Over,members])
  rw [List.map_id] at d
  exact gap o.1 d

theorem unitLaw : Dominates UnitRows Q P ↔ Covers Q P :=
  ⟨necessary,enoughUnit⟩

theorem law : Dominates AllRows Q P ↔ Covers Q P ∧ (Enabled P → Enabled Q) := by
  refine ⟨fun a => ⟨necessary ?_,enabled a⟩,fun b => enough b.1 b.2⟩
  exact fun I H G B h g _ _ => a I H G B h g trivial trivial

#print axioms missing
#print axioms necessary
#print axioms unitLaw
#print axioms law
end HistoryCover
end Envelope
