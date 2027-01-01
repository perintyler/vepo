import ReachFreeLaw
namespace Envelope
namespace HistoryClosed
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A F' : Nat → Nat → Prop}

theorem edge (s : DAG A) (p : I x) (q : I y) (z : x≠y) :
    A x y ↔ Best (row I A) [x,y] y 1 := by
  constructor
  · intro a
    have w : row I A x y 1 := ⟨p,.step a (.self _)⟩
    have no : ¬row I A y x 1 := by
      intro h
      have := s _ _ (Rewire.append w.2 h.2)
      omega
    exact HistoryReachFree.direct (Rewire.units ..) q z w no
  intro a
  obtain ⟨i,j,r,t,l⟩ := HistoryPairCost.split a.1
  have b : i≠0 := fun e => z ((Rewire.units ..).zero _ _ (e ▸ r))
  have g : i=1 := by omega
  subst i
  cases r.2 with
  | step a h => cases h;exact a

theorem detect (h : Rewire.Box I A B) (s : DAG A) (p : I x) (q : I y) (z : x≠y) :
    A x y ↔ Probe (row I A) B x y y (HistoryPairRead.length x y 1) := by
  rw [off (Rewire.cut h) (Rewire.units ..) p q z.symm (by unfold HistoryPairRead.length;omega),
    HistoryClosed.edge s p q z]
  refine ⟨fun b => ⟨1,b,Nat.le_refl _⟩,?_⟩
  rintro ⟨n,b,l⟩
  have v := b.1
  obtain ⟨i,j,r,_,e⟩ := HistoryPairCost.split v
  have u : i≠0 := fun a => z ((Rewire.units ..).zero _ _ (a ▸ r))
  unfold HistoryPairRead.length at l
  exact (show n=1 by omega) ▸ b

#print axioms edge
#print axioms detect
end HistoryClosed
end Envelope
