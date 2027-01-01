import PairSame
namespace Envelope
namespace HistoryPairCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryDeep
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem distance (l : i≤C) : Ceiling C Visible (fork i C) := by
  rintro x y _ ⟨v,t⟩
  apply Nat.le_trans ((Copies.shortest ⟨v,t⟩).2 v t)
  rcases t.2 with ⟨_,rfl⟩|⟨_,rfl⟩
  · omega
  split <;> omega

theorem lower (p : 2≤C) (l : 2≤k) (b : 2≤n) (a : Active P)
    (f : ∀ w, Q w → w.length≤2) (t : Capped C d k m n Q P) : 2*C+1≤d := by
  apply Classical.byContradiction
  intro z
  obtain ⟨w,x,r⟩ := a
  have j := t _ _ _ _ (fit l) (HistoryDeep.bound C C) (HistoryDeep.bound (C-1) C)
    (HistoryDeep.unit (by omega) (by omega)) (HistoryDeep.unit (by omega) (by omega))
    (distance (Nat.le_refl _)) (distance (by omega))
    (fun _ y E e g h _ => HistoryPairCost.free p (by omega) (f _ y) E e g h) _ x
  exact HistoryDeep.changed (by omega : C+C≠C-1+C) r b j

theorem pair (p : 2≤C) (l : 2≤k) (b : 2≤n)
    (t : Capped C d k m n HistoryAcyclic.pairTest HistoryAcyclic.pairTest) :
    2*C+1≤d := by
  apply HistoryPairCost.lower p l b _ _ t
  · exact ⟨[0,1],by simp [HistoryAcyclic.pairTest,listed],mixedLaw.mp (by decide)⟩
  intro w q
  have e : w=[0,1] := List.mem_singleton.mp q
  simp [e]

#print axioms distance
#print axioms lower
#print axioms pair
end HistoryPairCost
end Envelope
