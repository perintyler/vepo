import TerminalLaw
namespace Envelope
namespace HistoryTerminal
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def endpoints (F : Nat → Nat) (n : Nat) : List Cut := [(F 0,F (n-1),n-2)]

theorem ready (h : Names I B n F r) (l : Line I B r A) (t : 2≤n) :
    OK I B (endpoints F n) A := by
  refine ⟨l.1,l.2.1,l.2.2.1,?_⟩
  intro q e
  obtain ⟨p,u⟩ := h.1 0 (by omega)
  obtain ⟨v,w⟩ := h.1 (n-1) (by omega)
  simp only [endpoints,List.mem_singleton] at e
  subst q
  refine ⟨p,v,?_,?_⟩
  · change F 0≠F (n-1)
    intro z
    have := congrArg r z;omega
  intro a b
  have j := l.2.2.1 _ _ v b
  have := l.2.2.2.1 _ _ v j b
  have := (h.2 _ j).1
  omega

theorem chain (h : Names I B n F r) (t : i+k<n) :
    Route (bare I r) (F i) (F (i+k)) k := by
  induction k generalizing i with
  | zero => exact .self _
  | succ k ih =>
    rw [show i+k.succ=i+1+k by omega]
    obtain ⟨p,u⟩ := h.1 i (by omega)
    obtain ⟨q,v⟩ := h.1 (i+1) (by omega)
    exact .step ⟨p,q,by omega,by omega⟩ (ih (i:=i+1) (by omega))

theorem exactRank (p : Route (bare I r) x y k) : r x+k=r y := by
  induction p with
  | self => rfl
  | step a _ ih => have := a.2.2.2;omega

theorem lineLaw (h : Names I B n F r) (l : Line I B r D) (t : 2≤n) :
    Match I B (endpoints F n) (bare I r) D ↔
      Substitutable I (row I (bare I r)) (row I D) := by
  apply HistoryTerminal.sufficient (ready h (bareOK h).1 t) (ready h l t)
  · intro x y e
    exact l.2.2.2.2 _ _ e.1 e.2.1 e.2.2.2
  intro a b e
  obtain ⟨u,v,w,z⟩ := e
  have g := l.2.2.2.1 _ _ u v z
  have f : r a+1≠r b := fun y => w ⟨u,v,g,y⟩
  obtain ⟨o,p,_⟩ := h.2 _ u
  obtain ⟨j,q,_⟩ := h.2 _ v
  refine ⟨_,List.mem_singleton_self _,?_,?_⟩
  · rintro ⟨k,c,m⟩
    change Route _ (F 0) (F (n-1)) k at c
    change k≤n-2 at m
    have := exactRank c
    rw [(h.1 0 (by omega)).2,(h.1 (n-1) (by omega)).2] at this
    omega
  have a' := chain (i:=0) (k:=r a) h (by omega)
  have b' := chain (i:=r b) (k:=n-1-r b) h (by omega)
  rw [Nat.zero_add,p] at a'
  rw [show r b+(n-1-r b)=n-1 by omega,q] at b'
  exact ⟨_,_,a',b',by change _≤n-2;omega⟩

#print axioms ready
#print axioms chain
#print axioms exactRank
#print axioms lineLaw
end HistoryTerminal
end Envelope
