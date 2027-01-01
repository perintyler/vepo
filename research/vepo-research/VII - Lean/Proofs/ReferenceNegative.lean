import ReferenceList
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {P : Hints}

theorem deny (h : Names I B n F r) (l : Line I B r A) (d : Line I B r D)
    (s : Sparse I r A) (t : Sparse I r D) (o : Describes I r A P) (p : I x)
    (v : P x=none) (a : r x+1<i) (b : i+m≤n)
    (u : SameBits B (row I A) (row I D) (negative F x (P (F (r x+1))) i m)) :
    ∀ j, i≤j → j<i+m → ¬D x (F j) := by
  have single : ∀ j, r x+1<j → j<n →
      (Bit B (row I A) (HistoryEdgeCount.ask (x,F j)) ↔
       Bit B (row I D) (HistoryEdgeCount.ask (x,F j))) → ¬D x (F j) := by
    intro j w b' e u'
    obtain ⟨q,r'⟩ := h.1 _ b'
    have z : x≠F j := fun f => by have := congrArg r f;omega
    have y := (HistoryClosed.detect l.1 l.2.1 p q z).mpr
      (e.mpr ((HistoryClosed.detect d.1 d.2.1 p q z).mp u'))
    have := (o _ p _).mpr ⟨y,by omega⟩
    rw [v] at this;cases this
  induction i,m using negative.induct F x (P (F (r x+1))) with
  | case1 => intros;omega
  | case2 i =>
    intro j r z
    have e : j=i := by omega
    subst j
    exact single i a (by omega) (u _ (by simp [negative]))
  | case3 i m e ih =>
    rw [negative,ite_eq_left e] at u
    intro j r z
    by_cases w : j<i+2
    · apply single j (by omega) (by omega)
      apply u
      rcases (show j=i ∨ j=i+1 by omega) with rfl|rfl <;> simp
    exact ih (by omega) (by omega) (fun _ y => u _ (by simp [y])) j (by omega) (by omega)
  | case4 i m e ih =>
    rw [negative,ite_eq_right e] at u
    intro j r z
    by_cases w : j<i+2
    · obtain ⟨q,g⟩ := h.1 (i+1) (by omega)
      obtain ⟨y,f⟩ := h.1 i (by omega)
      intro r'
      apply absent h l s o p q y (by omega) (by omega) v e
      apply (u _ (List.mem_cons_self ..)).mpr
      apply HistoryReference.double d t p q y (by omega) (by omega)
      rcases (show j=i ∨ j=i+1 by omega) with rfl|rfl <;> simp [r']
    exact ih (by omega) (by omega) (fun _ y => u _ (by simp [y])) j (by omega) (by omega)

#print axioms deny
end HistoryReference
end Envelope
