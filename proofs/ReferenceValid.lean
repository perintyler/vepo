import ReferenceAll
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {P : Hints}

theorem small {j : Nat} (p : I x) (q : I y) (l : j≤2) :
    PairOK I ((x,y),HistoryPairRead.length x y j) := by
  have a : 1≤HistoryPairRead.length x y j ∧ HistoryPairRead.length x y j≤4 := by
    unfold HistoryPairRead.length HistoryPairRead.offset;split <;> omega
  exact ⟨⟨p,q,a.1⟩,a.2⟩

theorem negValid {stop : Option Nat} (h : Names I B n F r) (p : I x) (b : i+m≤n) :
    ∀ q∈negative F x stop i m, PairOK I q := by
  induction i,m using negative.induct F x stop with
  | case1 => simp [negative]
  | case2 i =>
    intro q e
    simp [negative] at e
    subst q
    exact small (j:=1) p (h.1 _ (by omega)).1 (by decide)
  | case3 i m e ih =>
    rw [negative,ite_eq_left e]
    simp only [List.forall_mem_cons]
    exact ⟨small (j:=1) p (h.1 _ (by omega)).1 (by decide),
      small (j:=1) p (h.1 _ (by omega)).1 (by decide),ih (by omega)⟩
  | case4 i m e ih =>
    rw [negative,ite_eq_right e]
    simp only [List.forall_mem_cons]
    exact ⟨small (j:=2) p (h.1 _ (by omega)).1 (by decide),ih (by omega)⟩

theorem valid (h : Names I B n F r) (l : Line I B r A) (o : Describes I r A P) :
    ∀ q∈certificate F P n, PairOK I q := by
  suffices a : ∀ m i, i+m≤n-2 → ∀ q∈collect F P n i m, PairOK I q from a _ _ (by omega)
  intro m
  induction m with
  | zero => simp [collect]
  | succ m ih =>
    intro i b q e
    rw [collect,List.mem_append] at e
    rcases e with e|e
    · have p := (h.1 i (by omega)).1
      unfold source at e
      split at e
      · next y t =>
        have g := l.2.2.1 _ _ p ((o _ p y).mp t).1
        simp at e
        subst q
        exact small (j:=1) p g (by decide)
      exact negValid h p (by omega) q e
    exact ih (i+1) (by omega) _ e

#print axioms small
#print axioms negValid
#print axioms valid
end HistoryReference
end Envelope
