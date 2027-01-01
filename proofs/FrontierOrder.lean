import FrontierExact
namespace Envelope
namespace HistoryFrontier
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {J : Row}

theorem sum (h : HistoryFrontier.Improves H G) (s : Envelope.Sum H w c n) :
    ∃ k, Envelope.Sum G w c k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨_,s,by omega⟩
  | cons x w ih =>
    obtain ⟨i,j,p,q,t⟩ := s
    obtain ⟨m,u,v⟩ := h _ _ _ p
    obtain ⟨l,a,b⟩ := ih q
    exact ⟨m+l,⟨_,_,u,a,rfl⟩,by omega⟩

theorem word (h : HistoryFrontier.Improves H G) : Envelope.Improves H G w := by
  intro c n s
  obtain ⟨k,p,r⟩ := HistoryFrontier.sum h s
  exact ⟨_,_,p,by unfold Before;omega⟩

theorem step (h : Envelope.Improves H J w) (g : Envelope.Improves J G w) :
    Envelope.Improves H G w := by
  intro c n s
  obtain ⟨i,m,p,o⟩ := h c n s
  obtain ⟨j,k,q,u⟩ := g i m p
  exact ⟨_,_,q,by unfold Before at *;omega⟩

theorem back (e : Exact H G w) : Envelope.Improves G H w := by
  intro c n s
  obtain ⟨i,m,b⟩ := attain s
  exact ⟨i,m,((e i m).mpr b).1,b.2 _ _ s⟩

theorem between (h : Envelope.Improves H J w) (g : Envelope.Improves J G w)
    (e : Exact H G w) : Exact H J w := by
  have r := HistoryFrontier.step g (back e)
  exact fun _ _ => ⟨Envelope.transfer h r,Envelope.transfer r h⟩

#print axioms sum
#print axioms word
#print axioms step
#print axioms back
#print axioms between
end HistoryFrontier
end Envelope
