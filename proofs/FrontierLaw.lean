import FrontierOrder
namespace Envelope
namespace HistoryFrontier
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Passes (I : Nat → Prop) (B : Nat) (qs : List Request) (G : Row) :=
  ∀ q∈qs, Accept I B G q

variable {qs : List Request} {L : List Row} {r' : Row → Row → Prop}

theorem law (h : Bound I H B) (u : UnitRows I H)
    (v : ∀ G∈L, Bound I G B ∧ UnitRows I G)
    (p : ∀ q∈qs, ValidRequest I H q)
    (t : ∀ X Y Z, r' X Y → r' Y Z → r' X Z)
    (m : ∀ G∈L, ∀ J∈L, r' J G → ∀ q∈qs,
      let w := q.head::q.tail
      (Envelope.Improves H J w ∧ Envelope.Improves J G w) ∨
      (Envelope.Improves G J w ∧ Envelope.Improves J H w)) :
    (∀ G∈L, Passes I B qs G ↔ Substitutable I H G) ↔
    (∀ G, Minimal r' L (fun F => ¬Substitutable I H F) G → ¬ Passes I B qs G) := by
  apply criterion t
  · intro G a e q b
    obtain ⟨g,f⟩ := v G a
    apply (HistoryFrontier.check h g (p q b)).mpr
    obtain ⟨i,o,z,_⟩ := p q b
    apply (Envelope.full h g u f).mp e
    · intro x l
      rcases List.mem_cons.mp l with rfl|l
      · exact i
      exact o x l
    have : 0<q.tail.length := List.length_pos_iff.mpr z
    simp only [List.length_cons]
    omega
  intro G a J b _ _ l s q c
  have e := (HistoryFrontier.check h (v G a).1 (p q c)).mp (s _ c)
  apply (HistoryFrontier.check h (v J b).1 (p q c)).mpr
  rcases m G a J b l q c with ⟨i,j⟩|⟨i,j⟩
  · exact between i j e
  have z := between i j (fun _ _ => (e _ _).symm)
  exact fun _ _ => (e _ _).trans (z _ _)

theorem monotone (h : Bound I H B) (u : UnitRows I H)
    (v : ∀ G∈L, Bound I G B ∧ UnitRows I G)
    (p : ∀ q∈qs, ValidRequest I H q) (a : ∀ G∈L, HistoryFrontier.Improves H G) :
    (∀ G∈L, Passes I B qs G ↔ Substitutable I H G) ↔
    (∀ G, Minimal HistoryFrontier.Improves L (fun F => ¬Substitutable I H F) G →
      ¬ Passes I B qs G) :=
  HistoryFrontier.law h u v p (fun _ _ _ => HistoryFrontier.trans)
    (fun _ _ _ b l _ _ => .inl ⟨word (a _ b),word l⟩)

#print axioms law
#print axioms monotone
end HistoryFrontier
end Envelope
