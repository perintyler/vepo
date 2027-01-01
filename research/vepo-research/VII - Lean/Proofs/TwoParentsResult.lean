import TwoParentsFive
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem result (h : Names I B n F r) (l : Line I B r A) (d' : Line I B r D)
    (s : Sparse I r A) (t : Sparse I r D)
    (m : HistoryEdgeCount.Has I B (row I A) f) (o : HistoryEdgeCount.Has I B (row I D) g)
    (i : I a) (j : I b) (u : I c) (v : I d) (w : I e)
    (x : r a+1=r b) (y : r b+1=r c) (z : r c+1=r d) (b' : r d+1=r e) :
    Valid I f g 5 (Six A D a b c d e) (HistoryTwoParents.check a b c d e) := by
  obtain ⟨p,q,h₁,h₂,h₃⟩ := clauses (prune s i j x y z b') (prune t i j x y z b')
  have ne : b≠d := by rintro rfl;omega
  apply branchLaw (P:=A b d) (Q:=D b d) ⟨j,v,by simp [HistoryEdgeCount.ask,HistoryPairRead.length]⟩
    (arcRead l m j v ne) (arcRead d' o j v ne) p
  · intro e₁ e₂
    apply HistoryTwoParents.replace (scanResult _ l d' m o) (h₁ e₁ e₂)
    simp [Proper,i,u,v,w];grind
  intro e₁ e₂
  apply branchLaw (P:=A a c ∨ A a d) (Q:=D a c ∨ D a d)
    ⟨i,v,by simp [combo,HistoryPairRead.length]⟩ (four h l s m i v u j x y z e₁)
    (four h d' t o i v u j x y z e₂) q
  · intro a₁ a₂
    apply HistoryTwoParents.replace (scanResult _ l d' m o) (h₂ e₁ e₂ a₁ a₂)
    simp [Proper,i,j,u,w];grind
  intro a₁ a₂
  apply HistoryTwoParents.replace (scanResult _ l d' m o) (h₃ e₁ e₂ a₁ a₂)
  simp [Proper,i,j,u,w];grind

#print axioms result
end HistoryTwoParents
end Envelope
