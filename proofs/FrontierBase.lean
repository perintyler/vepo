import TerminalLine
namespace Envelope
namespace HistoryFrontier
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {r' : X → X → Prop} {L : List X} {z' : X} {p : X → Prop}

def Minimal (r' : X → X → Prop) (L : List X) (p : X → Prop) (x : X) :=
  x∈L ∧ p x ∧ ∀ y∈L, p y → r' y x → r' x y

theorem selectMin (t : ∀ x y z, r' x y → r' y z → r' x z)
    (e : ∃ x∈L, p x) : ∃ x, Minimal r' L p x := by
  induction L with
  | nil => simp at e
  | cons a l ih =>
    by_cases f : ∃ x∈l, p x
    · obtain ⟨x,u,v,w⟩ := ih f
      by_cases h : p a ∧ r' a x ∧ ¬r' x a
      · refine ⟨a,by simp,h.1,?_⟩
        intro y m n j
        rcases List.mem_cons.mp m with rfl|b
        · exact j
        exact False.elim (h.2.2 (t _ _ _ (w y b n (t _ _ _ j h.2.1)) j))
      refine ⟨x,List.mem_cons_of_mem _ u,v,?_⟩
      intro y m n j
      rcases List.mem_cons.mp m with rfl|b
      · exact Classical.byContradiction (fun r => h ⟨n,j,r⟩)
      exact w y b n j
    have q : p a := by
      obtain ⟨x,m,v⟩ := e
      rcases List.mem_cons.mp m with rfl|b
      · exact v
      exact False.elim (f ⟨x,b,v⟩)
    refine ⟨a,by simp,q,?_⟩
    intro y m n j
    rcases List.mem_cons.mp m with rfl|b
    · exact j
    exact False.elim (f ⟨y,b,n⟩)

#print axioms selectMin
end HistoryFrontier
end Envelope
