import FrontierBase
namespace Envelope
namespace HistoryFrontier
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem criterion {r' : X → X → Prop} {L : List X} {good pass : X → Prop}
    (t : ∀ x y z, r' x y → r' y z → r' x z)
    (safe : ∀ x∈L, good x → pass x)
    (down : ∀ x∈L, ∀ y∈L, ¬good x → ¬good y → r' y x → pass x → pass y) :
    (∀ x∈L, pass x ↔ good x) ↔ (∀ x, Minimal r' L (fun z => ¬good z) x → ¬pass x) := by
  refine ⟨fun h x e m => e.2.1 ((h x e.1).mp m),?_⟩
  intro h x a
  refine ⟨fun m => ?_,safe x a⟩
  apply Classical.byContradiction
  intro n
  obtain ⟨y,b,⟨u,v⟩,w⟩ := selectMin (p:=fun z => ¬good z ∧ pass z) t ⟨x,a,n,m⟩
  exact h y ⟨b,u,fun z c d e => w z c ⟨d,down y b z c u d e v⟩ e⟩ v

def Improves (H G : Row) := ∀ x c n, H x c n → ∃ k, G x c k ∧ k≤n

theorem trans {J : Row} (p : Improves H G) (q : Improves G J) : Improves H J := by
  intro x c n h
  obtain ⟨k,b,t⟩ := p _ _ _ h
  obtain ⟨m,u,v⟩ := q _ _ _ b
  exact ⟨_,u,by omega⟩

theorem graph (s : ∀ a b, A a b → D a b) : Improves (row I A) (row I D) := by
  intro x c n h
  exact ⟨n,⟨h.1,liftPath s h.2⟩,Nat.le_refl _⟩

#print axioms criterion
#print axioms trans
#print axioms graph
end HistoryFrontier
end Envelope
