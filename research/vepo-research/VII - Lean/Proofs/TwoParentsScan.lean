import TwoParentsStep
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Match (A D : Nat → Nat → Prop) (ps : List Pair) :=
  ∀ p∈ps, A p.1 p.2 ↔ D p.1 p.2

def Proper (I : Nat → Prop) (ps : List Pair) :=
  ∀ p∈ps, I p.1 ∧ I p.2 ∧ p.1≠p.2

theorem arcRead (l : Line I B r A) (m : HistoryEdgeCount.Has I B (row I A) f)
    (p : I x) (q : I y) (z : x≠y) : f (HistoryEdgeCount.ask (x,y))=y ↔ A x y :=
  (observed m p q).trans (HistoryClosed.detect l.1 l.2.1 p q z).symm

theorem scanResult {ps : List Pair} (p : Proper I ps) (l : Line I B r A) (d : Line I B r D)
    (m : HistoryEdgeCount.Has I B (row I A) f) (o : HistoryEdgeCount.Has I B (row I D) g) :
    Valid I f g ps.length (HistoryTwoParents.Match A D ps) (scan ps) := by
  obtain ⟨v,a,w⟩ := scanLaw f g ps
  refine ⟨v.trans ?_,a,?_⟩
  · unfold HistoryTwoParents.Match
    apply forall_congr'
    rintro ⟨x,y⟩
    apply forall_congr'
    intro b
    obtain ⟨i,j,z⟩ := p _ b
    exact iff_congr (arcRead l m i j z) (arcRead d o i j z)
  intro q u
  obtain ⟨⟨x,y⟩,y',rfl⟩ := w _ u
  obtain ⟨i,j,_⟩ := p _ y'
  have ok : Allowed I (HistoryEdgeCount.ask (x,y)) :=
    ⟨i,j,by simp [HistoryEdgeCount.ask,HistoryPairRead.length]⟩
  exact ⟨ok,ok⟩

theorem replace {goal other : Prop} {t : Tester} (v : Valid I f g k goal t)
    (a : goal ↔ other) : Valid I f g k other t := ⟨v.1.trans a,v.2⟩

#print axioms arcRead
#print axioms scanResult
#print axioms replace
end HistoryTwoParents
end Envelope
