import TwoParentsPool
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Valid (I : Nat → Prop) (f g : Reader) (k : Nat) (goal : Prop) (s : Tester) :=
  (readout (joint f g) s=true ↔ goal) ∧ (trace (joint f g) s).length≤k ∧
  ∀ q∈trace (joint f g) s, Allowed I q.1 ∧ Allowed I q.2

def branch (q : Ask) (yes no : Tester) : Tester :=
  .ask (q,q) fun a =>
    if a.1=q.1.2 then (if a.2=q.1.2 then yes else .stop false)
    else (if a.2=q.1.2 then .stop false else no)

theorem branchLaw {q : Ask} {P Q goal : Prop} {yes no : Tester}
    (u : Allowed I q) (p : f q=q.1.2 ↔ P) (a : g q=q.1.2 ↔ Q)
    (same : goal → (P ↔ Q))
    (y : P → Q → Valid I f g k goal yes) (n : ¬P → ¬Q → Valid I f g k goal no) :
    Valid I f g (k+1) goal (branch q yes no) := by
  have next {t : Tester} (v : Valid I f g k goal t) :
      (readout (joint f g) t=true ↔ goal) ∧
      ((q,q)::trace (joint f g) t).length≤k+1 ∧
      ∀ z∈(q,q)::trace (joint f g) t, Allowed I z.1 ∧ Allowed I z.2 := by
    refine ⟨v.1,Nat.succ_le_succ v.2.1,?_⟩
    intro z i
    rcases List.mem_cons.mp i with rfl|h
    · exact ⟨u,u⟩
    exact v.2.2 z h
  unfold Valid
  rw [branch,readout,trace]
  change (readout (joint f g) (if f q=q.1.2 then (if g q=q.1.2 then yes else .stop false)
    else (if g q=q.1.2 then .stop false else no))=true ↔ goal) ∧ _
  by_cases h : f q=q.1.2 <;> by_cases j : g q=q.1.2
  · simpa only [HistoryEdgeCount.joint,h,j,ite_true] using next (y (p.mp h) (a.mp j))
  · have v : ¬goal := fun t => j (a.mpr ((same t).mp (p.mp h)))
    simpa only [HistoryEdgeCount.joint,h,j,ite_true,ite_false] using next (t:=.stop false)
      (by simp [Valid,readout,trace,v])
  · have v : ¬goal := fun t => h (p.mpr ((same t).mpr (a.mp j)))
    simpa only [HistoryEdgeCount.joint,h,j,ite_true,ite_false] using next (t:=.stop false)
      (by simp [Valid,readout,trace,v])
  simpa only [HistoryEdgeCount.joint,h,j,ite_false] using next (n (mt p.mpr h) (mt a.mpr j))

#print axioms branchLaw
end HistoryTwoParents
end Envelope
