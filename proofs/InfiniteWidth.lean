import BudgetGraphLeast
import SingleWidth
namespace Envelope
namespace HistoryInfinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBudgetGraph
variable {on detour : Bool}

def Plain (w : Word) := w.Nodup

theorem limited (a : 1≤m) :
    (∃ d, Transfer d k m 1 Q P) ↔ ∃ d, CoversAt k (HistoryHorizon.Short d Q) P := by
  rw [HistoryBudgetGraph.rows,HistoryBudgetGraph.Criterion,ite_eq_left (Nat.le_refl 1)]
  apply exists_congr
  intro d
  rw [HistoryJoin.law a (Nat.le_refl _),ite_eq_right (by omega),HistoryInterface.exactLaw]

theorem enough (h : ∀ d, 2≤d → Wide Q d) : Within k Q P := by
  intro I H G B _ b g r s t
  exact (coversEvery.mpr h P) I H G B b g r s t

theorem plainWide (d : Nat) (_ : 2≤d) : Wide Plain d :=
  ⟨List.range d,List.nodup_range,Nat.le_of_eq (rangeWidth _).symm⟩

theorem ordinary (a : 1≤m) (k : Nat) (P : Policy) :
    HistoryJoin.Tests k m 1 Plain P := by
  rw [HistoryJoin.law a (Nat.le_refl _),ite_eq_right (by omega)]
  exact enough plainWide

theorem necessary (h : CoversAt k (HistoryHorizon.Short d Plain) P) (p : Targets k P v) :
    HistoryWidth.Small d v := by
  obtain ⟨w,⟨b,l⟩,u,t,m,f,r⟩ := h _ p
  rw [nodupWidth b] at l
  exact ⟨_,by simpa using positive m,by simpa using Nat.le_trans (faceLe t) l,r⟩

#print axioms limited
#print axioms enough
#print axioms plainWide
#print axioms ordinary
#print axioms necessary
end HistoryInfinite
end Envelope
