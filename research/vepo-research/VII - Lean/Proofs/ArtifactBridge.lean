import ArtifactChain
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

def bridge (w : Word) : Packet :=
  ⟨w.eraseDups,HistoryBridge.emit w (mark w 0) (mark w 1) true,
    HistoryBridge.emit w (mark w 0) (mark w 1) false,HistoryBridge.ceiling w,
    CoverDAG.source w (mark w 1),center w⟩

theorem bridgeLaw (r : Mixed w) (z : ¬Supplied Q w)
    (t : P w ∨ (1≤n ∧ Targets k P w)) : Valid 0 n Q P (bridge w) := by
  have p := marks r
  have e : ∀ on, graph (HistoryBridge.emit w (mark w 0) (mark w 1) on)=
      HistoryBridge.graph w (mark w 0) (mark w 1) on := HistoryBridge.printedEq p
  dsimp only [Valid,bridge]
  rw [support,e,e]
  refine ⟨Arms.distinct w,HistoryBridge.finite p true,HistoryBridge.finite p false,
    HistoryBridge.dag p true,HistoryBridge.dag p false,HistoryBridge.edge p,?_⟩
  intro h
  have y := h ((HistoryBridge.detect p).mpr z)
  rcases t with q|⟨l,q⟩
  · exact HistoryBridge.identity p n (y _ q)
  exact HistoryBridge.projected p l q y

theorem directRaw (h : w∈HistoryBudget.holes T S) :
    Valid 0 0 (listed T) (listed S) (bridge w) := by
  obtain ⟨t,m,z⟩ := HistoryBudget.holesLaw.mp h
  exact bridgeLaw (k:=0) m z (.inl t)

theorem directImage (h : w∈HistoryBudget.holes T (HistorySolver.project (span S) S)) :
    Valid 0 1 (listed T) (listed S) (bridge w) := by
  obtain ⟨t,m,z⟩ := HistoryBudget.holesLaw.mp h
  exact bridgeLaw m z (.inr ⟨Nat.le_refl _,HistorySolver.member t⟩)

#print axioms bridgeLaw
#print axioms directRaw
#print axioms directImage
end HistoryArtifact
end Envelope
