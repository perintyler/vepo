import BudgetGraphCore
namespace Envelope
namespace HistoryBudgetGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph
variable {on detour : Bool}

theorem truncate (t : Cuts d k m n Q P) :
    HistoryJoin.Tests k m n (HistoryHorizon.Short (d+k) Q) P := by
  apply HistoryDeletion.cuts.mp
  intro I X Y B i j a h g r s o q
  apply t _ _ _ _ _ _ a h g r s o
  intro w p
  by_cases b : width w≤d+k
  · exact restrict (q _ ⟨p,b⟩)
  exact vacant a (by omega)

theorem suffice (l : n≤1) (s : HistoryJoin.Tests k m n (HistoryHorizon.Short d Q) P) :
    Transfer d k m n Q P := by
  by_cases b : 1≤m
  · exact HistoryHorizon.subset b ((HistoryHorizon.reduce b l).mp s)
  rw [show m=0 by omega] at s ⊢
  apply HistoryHorizon.zero.mpr
  constructor
  · exact fun I H G B a h g r t q => s I H G B a h g r t (fun _ p => q _ p.1)
  intro a t
  obtain ⟨w,⟨q,z⟩,e⟩ := needed s a t
  exact ⟨w,q,e,by omega⟩

def Criterion (k m n : Nat) (Q P : Policy) :=
  if n≤1 then ∃ d, HistoryJoin.Tests k m n (HistoryHorizon.Short d Q) P
  else HistoryDirect.Small k P

theorem necessary (t : Cuts d k m n Q P) : HistoryBudgetGraph.Criterion k m n Q P := by
  unfold HistoryBudgetGraph.Criterion
  split
  · exact ⟨d+k,truncate t⟩
  exact HistoryDeepGraph.necessary (by omega) t

theorem existence (s : HistoryBudgetGraph.Criterion k m n Q P) :
    ∃ d, Transfer d k m n Q P := by
  unfold HistoryBudgetGraph.Criterion at s
  split at s
  · next l =>
      obtain ⟨d,t⟩ := s
      exact ⟨d,suffice l t⟩
  exact ⟨0,(HistoryDeep.law (by omega)).mpr s⟩

theorem increase (t : Cuts d k m n Q P) : Transfer (d+k) k m n Q P := by
  by_cases l : n≤1
  · exact suffice l (truncate t)
  exact (HistoryDeep.law (by omega)).mpr (HistoryDeepGraph.necessary (by omega) t)

#print axioms truncate
#print axioms suffice
#print axioms necessary
#print axioms existence
#print axioms increase
end HistoryBudgetGraph
end Envelope
