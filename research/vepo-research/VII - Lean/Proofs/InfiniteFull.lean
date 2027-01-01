import InfiniteGap
namespace Envelope
namespace HistoryInfinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBudgetGraph
variable {on detour : Bool}

theorem direct (v : Word) (p : Mixed v) : Supplied Full v :=
  ⟨v,trivial,p,id,fun _ _ _ _ h => h,by rw [List.map_id];intro;rfl⟩

theorem allInputs (l : n≤1) : Transfer d k m n Full P := by
  have e : Transfer d k 0 1 Full P := by
    apply HistoryHorizon.zero.mpr
    exact ⟨HistoryDirect.one.mpr (fun v t => HistoryInfinite.direct v t.1),
      fun _ _ => ⟨[0,1],trivial,mixedLaw.mp (by decide),
        Nat.le_trans (by decide : width [0,1]≤2) (by omega)⟩⟩
  intro I H G B a b g r s q w p
  exact HistoryJoin.raise l (e _ _ _ _ a b g r s (fun _ t => lower (Nat.zero_le m) (q _ t)) w p)

theorem contrast (l : 2≤k) (a : 1≤m) :
    HistoryJoin.Tests k m 1 Plain Full ∧ HistoryJoin.Tests k m 1 Full Plain ∧
    (∀ d, ¬HistoryDeepGraph.Cuts d k m 1 Plain Plain) ∧
    Transfer 0 k m 1 Full Full := by
  exact ⟨HistoryInfinite.ordinary a k Full,
    HistoryHorizon.ordinary (allInputs (d:=0) (Nat.le_refl _)),
    fun d => deletionGap d l a,allInputs (Nat.le_refl _)⟩

#print axioms direct
#print axioms allInputs
#print axioms contrast
end HistoryInfinite
end Envelope
