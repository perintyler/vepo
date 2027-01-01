import TerminalProbe
namespace Envelope
namespace HistoryTerminal
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def insertEdge (A : Nat → Nat → Prop) (a b x y : Nat) :=
  A x y ∨ x=a ∧ y=b

def Via (A : Nat → Nat → Prop) (x y k a b : Nat) :=
  ∃ i j, Route A x a i ∧ Route A b y j ∧ i+1+j≤k

theorem liftPath (le : ∀ x y, A x y → D x y) (p : Route A x y k) : Route D x y k := by
  induction p with
  | self => exact .self _
  | step e _ ih => exact .step (le _ _ e) ih

theorem through (le : ∀ x y, A x y → D x y) (e : D a b) (v : Via A x y k a b) :
    Fast D x y k := by
  obtain ⟨i,j,p,q,l⟩ := v
  exact ⟨_,Rewire.append (liftPath le p) (.step e (liftPath le q)),by omega⟩

theorem splitPath (p : Route (insertEdge A a b) x y k) :
    Route A x y k ∨ Via A x y k a b := by
  induction p with
  | self => exact .inl (.self _)
  | @step x z y n e _ ih =>
    rcases e with e|⟨rfl,rfl⟩
    · rcases ih with t|⟨i,j,f,g,l⟩
      · exact .inl (.step e t)
      exact .inr ⟨_,_,.step e f,g,by omega⟩
    right
    rcases ih with t|⟨i,j,_,g,l⟩
    · exact ⟨_,_,.self _,t,by omega⟩
    exact ⟨_,_,.self _,g,by omega⟩

theorem patch : Fast (insertEdge A a b) x y k ↔ Fast A x y k ∨ Via A x y k a b := by
  constructor
  · rintro ⟨n,p,l⟩
    rcases splitPath p with t|⟨i,j,f,g,w⟩
    · exact .inl ⟨_,t,l⟩
    exact .inr ⟨_,_,f,g,by omega⟩
  rintro (⟨n,p,l⟩|v)
  · exact ⟨_,liftPath (fun _ _ => Or.inl) p,l⟩
  exact through (fun _ _ => Or.inl) (.inr ⟨rfl,rfl⟩) v

#print axioms liftPath
#print axioms through
#print axioms splitPath
#print axioms patch
end HistoryTerminal
end Envelope
