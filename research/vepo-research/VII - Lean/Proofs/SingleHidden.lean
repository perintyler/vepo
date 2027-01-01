import SingleLimit
namespace Envelope
namespace HistorySingle
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistorySharp
variable {on detour : Bool}

theorem keepPicks (j : Mark w a b) (k : Prune.Narrow E 1)
    (s : Separate (members w) (link w a b true) E)
    (r : Separate (members w) (link w a b false) E)
    (z : ∀ v, Prune.Via (members w) E u v → 0<v.length → ¬Ratio v w) :
    ∀ i, Picks (Path E (link w a b true)) u i ↔ Picks (Path E (link w a b false)) u i := by
  intro i
  have e : ∀ v, Prune.Via (members w) E u v → Over (members w) v → 2≤v.length →
      (Picks (link w a b true) v i ↔ Picks (link w a b false) v i) :=
    fun _ p o l => and_congr Iff.rfl
      (exists_congr (HistoryDirect.off j (fun _ t => o _ t) (z _ p (by omega)) i))
  exact ⟨liftPick k s r (fun _ p o l => (e _ p o l).mp),
    liftPick k r s (fun _ p o l => (e _ p o l).mpr)⟩

def Missing (u w : Word) := ∀ F, ¬Ratio (u.map F) w

theorem hidden (j : Mark w a b) (m : CoprimeCount w) (t : Heavy w b) (l : d<w.length)
    (miss : Missing u w) :
    Limited d 1 (members w) (link w a b true) (link w a b false) u := by
  intro E _ s r k f F _ o
  have eq : maxima (Path E (link w a b true)) (u.map F)=
      maxima (Path E (link w a b false)) (u.map F) := by
    apply maximaEq o
    intro x y _ c _
    exact ⟨Leaves.pass s (fun x y u v => (equal (a:=a) (b:=b) x y u v).mp) c,
      Leaves.pass r (fun x y u v => (equal (a:=a) (b:=b) x y u v).mpr) c⟩
  refine ⟨eq,keepPicks j k s r ?_,?_⟩
  · intro v p _ q
    obtain ⟨D,h⟩ := HistoryBoth.entryMap k s
    have e := h _ _ p
    rw [List.map_map] at e
    exact miss _ (e.symm ▸ q : Ratio (u.map (D ∘ F)) w)
  rw [← eq]
  exact keepPicks j k s r fun _ p a => HistorySingle.avoid m t l j
    (HistoryDirect.unit ..) ⟨_,.inr ⟨rfl,rfl,rfl⟩⟩ s o p a f

#print axioms keepPicks
#print axioms hidden
end HistorySingle
end Envelope
