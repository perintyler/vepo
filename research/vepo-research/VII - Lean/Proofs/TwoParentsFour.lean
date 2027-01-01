import TwoParentsScan
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def combo (x y : Nat) : Ask := ((x,y),HistoryPairRead.length x y 2)

theorem four (h : Names I B n F r) (l : Line I B r A) (s : Sparse I r A)
    (m : HistoryEdgeCount.Has I B (row I A) f)
    (p : I x) (q : I y) (u : I z) (v : I t)
    (a : r x+1=r t) (b : r t+1=r z) (c : r z+1=r y)
    (no : ¬A t y) : f (combo x y)=y ↔ A x z ∨ A x y := by
  have single : ∀ w, A x w → A w y → w=z := by
    intro w e d
    have i := l.2.2.1 _ _ p e
    have j := l.2.2.2.1 _ _ p i e
    have k := l.2.2.2.1 _ _ i q d
    by_cases o : r w=r t
    · exact False.elim (no ((rankEq h i v o) ▸ d))
    exact rankEq h i u (by omega)
  have r' := m (combo x y) ⟨p,q,by simp [combo,HistoryPairRead.length]⟩
  rw [← pool l s p q u (by omega) c single]
  constructor
  · intro w;rw [w] at r';exact r'
  exact fun w => (unique r'.2.choose_spec w.2.choose_spec).1

theorem allEdges (h : Names I B n F r) (l : Line I B r A) (d : Line I B r D)
    (m : HistoryEdgeCount.Has I B (row I A) f) (o : HistoryEdgeCount.Has I B (row I D) g) :
    Match A D (HistoryShortcuts.schedule F n) ↔ Substitutable I (row I A) (row I D) := by
  have a : Proper I (HistoryShortcuts.schedule F n) := by
    rintro ⟨x,y⟩ p
    obtain ⟨i,j,z⟩ := (HistoryShortcuts.listed h).mp p
    exact ⟨i,j,by change x≠y;rintro rfl;omega⟩
  exact (scanResult a l d m o).1.symm.trans
    ((HistoryShortcuts.sufficient h (k:=(n-1)*(n-2)/2) (Nat.le_refl _)) _ _ _ _ l d m o).1

#print axioms four
#print axioms allEdges
end HistoryTwoParents
end Envelope
