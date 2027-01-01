import OldPadLaw
namespace Envelope
namespace HistoryFreshSolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def isolated (d k : Nat) (T S : List Word) :=
  HistoryHorizon.enough d k T S && (S.all fun w =>
    if HistorySolver.mixed w && decide (width w≤k) then
      T.any fun u => HistoryMutual.candidate d u w
    else true)

theorem isolatedLaw : isolated d k T S=true ↔
    HistoryOldPadding.Criterion d k (listed T) (listed S) := by
  rw [isolated,Bool.and_eq_true,enoughLaw,List.all_eq_true,HistoryOldPadding.Criterion]
  apply and_congr_right
  intro _
  constructor
  · intro a w b m l
    have h := a w b
    simp only [mixedEq.mpr m,decide_eq_true l,Bool.and_self,ite_true,
      List.any_eq_true,candidateLaw m] at h
    exact h
  intro a w b
  split
  · next p =>
    simp only [Bool.and_eq_true,mixedEq,decide_eq_true_eq] at p
    obtain ⟨u,v,s⟩ := a w b p.1 p.2
    exact List.any_eq_true.mpr ⟨u,v,(candidateLaw p.1).mpr s⟩
  rfl

theorem old (l : 1≤m) :
    isolated d k T S=true ↔ Transfer d k m 0 (listed T) (listed S) :=
  isolatedLaw.trans (HistoryOldPadding.law l).symm

#print axioms isolatedLaw
#print axioms old
end HistoryFreshSolve
end Envelope
