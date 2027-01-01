import MutualOff
namespace Envelope
namespace HistoryMutual
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp
variable {on detour : Bool}

def Raw (u w : Word) := 0<u.length ∧ ∃ F, Ratio (u.map F) w

def Supplies (d : Nat) (u w : Word) :=
  width u≤d+width w ∧ (Raw u w ∨ HistoryWidth.Small (min d (width u)) w)

def Condition (d k : Nat) (Q P : Policy) :=
  ∀ w, Targets k P w → ∃ u, Q u ∧ Supplies d u w

theorem keepPicks (k : Prune.Narrow E 1)
    (s : Separate (members w) (denseRow w true) E)
    (r : Separate (members w) (denseRow w false) E)
    (z : ∀ v, Prune.Via (members w) E u v → Over (members w) v → 2≤v.length → ¬Ratio v w) :
    ∀ i, Picks (Path E (denseRow w true)) u i ↔ Picks (Path E (denseRow w false)) u i := by
  intro i
  have e : ∀ v, Prune.Via (members w) E u v → Over (members w) v → 2≤v.length →
      (Picks (denseRow w true) v i ↔ Picks (denseRow w false) v i) :=
    fun _ p o l => and_congr Iff.rfl
      (exists_congr (HistoryMutual.off (fun _ t => o _ t) (z _ p o l) i))
  exact ⟨liftPick k s r (fun _ p o l => (e _ p o l).mp),
    liftPick k r s (fun _ p o l => (e _ p o l).mpr)⟩

theorem rawPick {F : Nat → Nat} (k : Prune.Narrow E 1)
    (s : Separate (members w) (denseRow w true) E)
    (r : Separate (members w) (denseRow w false) E) (miss : ¬Raw u w) :
    ∀ i, Picks (Path E (denseRow w true)) (u.map F) i ↔
      Picks (Path E (denseRow w false)) (u.map F) i := by
  apply keepPicks k s r
  intro v p _ l q
  obtain ⟨D,h⟩ := HistoryBoth.entryMap k s
  have e := h _ _ p
  rw [List.map_map] at e
  rw [← e,List.length_map] at l
  exact miss ⟨by omega,D ∘ F,by rw [e]; exact q⟩

#print axioms keepPicks
#print axioms rawPick
end HistoryMutual
end Envelope
