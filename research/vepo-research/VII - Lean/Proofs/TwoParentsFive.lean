import TwoParentsFour
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def check (a b c d e : Nat) : Tester :=
  branch (HistoryEdgeCount.ask (b,d)) (scan [(a,c),(a,d),(a,e),(c,e)])
    (branch (combo a d) (scan [(a,c),(b,e),(c,e)]) (scan [(a,e),(b,e),(c,e)]))

def Six (A D : Nat → Nat → Prop) (a b c d e : Nat) :=
  Match A D [(a,c),(a,d),(b,d),(a,e),(b,e),(c,e)]

def Exclusions (A : Nat → Nat → Prop) (a b c d e : Nat) :=
  (A b d → ¬A b e) ∧ (A a c → ¬A a d) ∧ ((A a c ∨ A a d) → ¬A a e)

theorem prune (s : Sparse I r A) (i : I a) (j : I b)
    (x : r a+1=r b) (y : r b+1=r c) (z : r c+1=r d) (w : r d+1=r e) :
    Exclusions A a b c d e := by
  refine ⟨fun p q => ?_,fun p q => ?_,?_⟩
  · have := s _ _ _ j p q (by omega) (by omega);subst e;omega
  · have := s _ _ _ i p q (by omega) (by omega);subst d;omega
  rintro (p|p) q <;> have := s _ _ _ i p q (by omega) (by omega) <;> subst e <;> omega

theorem clauses (h : Exclusions A a b c d e) (g : Exclusions D a b c d e) :
    (Six A D a b c d e → (A b d ↔ D b d)) ∧
    (Six A D a b c d e → ((A a c ∨ A a d) ↔ (D a c ∨ D a d))) ∧
    (A b d → D b d → (Match A D [(a,c),(a,d),(a,e),(c,e)] ↔ Six A D a b c d e)) ∧
    (¬A b d → ¬D b d → (A a c ∨ A a d) → (D a c ∨ D a d) →
      (Match A D [(a,c),(b,e),(c,e)] ↔ Six A D a b c d e)) ∧
    (¬A b d → ¬D b d → ¬(A a c ∨ A a d) → ¬(D a c ∨ D a d) →
      (Match A D [(a,e),(b,e),(c,e)] ↔ Six A D a b c d e)) := by
  simp only [Six,HistoryTwoParents.Match,List.forall_mem_cons,List.not_mem_nil,false_implies,
    implies_true,and_true]
  unfold Exclusions at h g
  grind

#print axioms prune
#print axioms clauses
end HistoryTwoParents
end Envelope
