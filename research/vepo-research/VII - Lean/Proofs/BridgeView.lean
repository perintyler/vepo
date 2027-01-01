import BridgeReach
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

theorem raw (p : Mark w a b) (s : v⊆w) :
    (∀ i, Picks (history w a b true) v i ↔ Picks (history w a b false) v i) ↔
      (2≤v.length → ¬Ratio v w) := by
  constructor
  · intro h l r
    have t := HistoryShape.two (w:=w) ⟨a,p.1,b,p.2.1,p.2.2⟩
    exact (changed p).2 ((HistoryBoth.proportional r l t).mp
      ((h _).mp ((HistoryBoth.proportional r l t).mpr (changed p).1)))
  intro z i
  rw [picks p s,picks p s]
  exact and_congr_right fun l => exists_congr (scores p s (z l) i)

theorem reduced (p : Mark w a b) (s : v⊆w) :
    maxima (history w a b true) v=maxima (history w a b false) v ∧
    ∀ i, Picks (history w a b true) (maxima (history w a b true) v) i ↔
      Picks (history w a b false) (maxima (history w a b false) v) i := by
  have e := maximaEq (I:=members w) (v:=v) (fun _ r => s r) (fun i j u t _ => reach p i j u t)
  refine ⟨e,?_⟩
  rw [e]
  apply (raw p (fun _ r => s (List.mem_eraseDups.mp (List.mem_filter.mp r).1))).mpr
  intro l r
  exact fewer p (v:=v) (on:=false)
    (HistoryCover.support (fun i => (r i).symm) (Nat.lt_of_lt_of_le (by decide) l))

theorem view (p : Mark w a b) (s : v⊆w) :
    Same (history w a b true) (history w a b false) v ↔ (2≤v.length → ¬Ratio v w) :=
  ⟨fun h => (raw p s).mp h.2.1,fun h => ⟨(reduced p s).1,(raw p s).mpr h,(reduced p s).2⟩⟩

#print axioms raw
#print axioms reduced
#print axioms view
end HistoryBridge
end Envelope
