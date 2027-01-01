import InfiniteExtract
namespace Envelope
namespace HistoryInfinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBudgetGraph
variable {on detour : Bool}

theorem finiteOnly (a : 1≤m) (l : 2≤k) :
    (∀ S, ∃ d, Transfer d k m 1 Plain (listed S)) ∧
      ¬∃ d, ∀ S, HistoryDeepGraph.Cuts d k m 1 Plain (listed S) := by
  refine ⟨fun _ => (finiteTarget a).mpr (HistoryInfinite.ordinary a _ _),?_⟩
  rintro ⟨d,t⟩
  apply deletionGap d l a
  intro I X Y B i j f h g r s b q w _
  exact t [w] I X Y B i j f h g r s b q w (by simp [listed])

theorem fixed (a : 1≤m) (l : 2≤k) :
    (∀ S, ∃ d, Transfer d k m 1 Full (listed S)) ∧
    (∀ S, ∃ d, Transfer d k m 1 Plain (listed S)) ∧
    Transfer 0 k m 1 Full Full ∧
    ¬∃ d, HistoryDeepGraph.Cuts d k m 1 Plain Full := by
  refine ⟨fun _ => ⟨0,allInputs (Nat.le_refl _)⟩,(finiteOnly a l).1,
    allInputs (Nat.le_refl _),?_⟩
  rintro ⟨d,t⟩
  apply (finiteOnly a l).2
  exact ⟨d,fun _ I X Y B i j f h g r s b q w _ => t I X Y B i j f h g r s b q w trivial⟩

#print axioms finiteOnly
#print axioms fixed
end HistoryInfinite
end Envelope
