import OldTest
namespace Envelope
namespace HistoryOld
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

theorem law (l : 1≤m) : Tests k m 0 Q P ↔ Check k Q P := by
  refine ⟨necessary,fun t => ?_⟩
  by_cases a : k<2
  · exact trivialCap a
  intro I H G B b h g r s q w p
  by_cases z : Mixed w
  · by_cases u : k<width w
    · exact (wide h g b u z).mpr (HistoryZero.observed t.1 (by omega) h g q p z)
    have d : Within k Q (HistoryAtom.One w) := by
      have e : Covers Q (HistoryAtom.One w) := by
        apply (HistoryAtom.target z).mpr
        exact Classical.byContradiction fun y => u (t.2 w ⟨p,z,y⟩)
      exact fun I H G B _ => unitLaw.mpr e I H G B
    exact HistoryJoin.raise (by decide : 0≤1)
      (HistoryBoth.law.mpr d I H G B b h g r s
        (fun _ x => HistoryJoin.raise l (q _ x)) w rfl)
  exact (HistoryZero.alone h g z).mpr (units r s)

theorem byWidth (l : 1≤m) :
    Tests k m 0 Q P ↔ HistoryZero.Needed k Q P ∧
      ∀ w, P w → Mixed w → width w≤k → ∃ u, Q u ∧ Matches u w := by
  rw [law l]
  refine and_congr Iff.rfl ⟨?_,?_⟩
  · exact fun h w p z a => Classical.byContradiction fun b =>
      Nat.not_le_of_lt (h w ⟨p,z,b⟩) a
  exact fun h w t => Nat.lt_of_not_ge fun a => t.2.2 (h w t.1 t.2.1 a)

#print axioms law
#print axioms byWidth
end HistoryOld
end Envelope
