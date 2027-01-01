import RegimeCurve
namespace Envelope
namespace HistoryBudget
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect

theorem monotone (a : i≤k) (b : m≤j) (c : t≤n) (h : Tests k m n Q P) :
    Tests i j t Q P := by
  rintro I H G B ⟨ids,l,p⟩ u v r s q w z
  exact HistoryJoin.raise c (h I H G B ⟨ids,Nat.le_trans l a,p⟩ u v r s
    (fun _ y => HistoryJoin.raise b (q _ y)) w z)

theorem diagonal (a : 1≤m) : Tests k m m Q P ↔ Tests k 1 1 Q P := by
  rw [HistoryJoin.law a a,ite_eq_right (by omega),
    HistoryJoin.law (Nat.le_refl 1) (Nat.le_refl 1),ite_eq_right (by omega)]

theorem loss : ∃ Q P, Tests 2 0 0 Q P ∧ ¬Tests 2 1 1 Q P := by
  refine ⟨listed [[0,1]],listed [[0,1,2]],?_⟩
  rw [← law,← law]
  decide +kernel

theorem gain : ∃ Q P, ¬Tests 2 0 0 Q P ∧ Tests 2 1 1 Q P := by
  refine ⟨listed [[0,0,1]],listed [[0,1]],?_⟩
  rw [← law,← law]
  decide +kernel

theorem pruning : check 2 0 1 [[0,0,1]] [[0,1,2]]=false ∧
    check 2 1 1 [[0,0,1]] [[0,1,2]]=true ∧
    direct [0,0,1] [0,0,1]=true ∧ direct [0,0,1] [0,1]=false := by
  decide +kernel

#print axioms monotone
#print axioms diagonal
#print axioms loss
#print axioms gain
#print axioms pruning
end HistoryBudget
end Envelope
