import DeepPure
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

theorem equiv (k : Nat) (on : Bool) :
    Substitutable Visible (table k on) (history k on) := by
  have a := HistoryDeep.bound (left k on) (k+1)
  have t := cut (box k on)
  exact (Envelope.full (raiseBound a (by omega : 3≤3*k+4)) t
    (HistoryDeepGraph.unit ..) (Rewire.units ..)).mpr (HistoryDeepGraph.pure k on)

theorem sep (s : Separate Visible (history k on) E) :
    Separate Visible (table k on) E :=
  ⟨s.1,fun _ _ _ p => s.2 _ _ _ (HistoryDeepGraph.add p)⟩

theorem via {U V : Row} (p : Same H U w) (q : Same H G w) (r : Same G V w) :
    Same U V w :=
  ⟨p.1.symm.trans (q.1.trans r.1),fun i =>
    (p.2.1 i).symm.trans ((q.2.1 i).trans (r.2.1 i)),fun i =>
    (p.2.2 i).symm.trans ((q.2.2 i).trans (r.2.2 i))⟩

theorem hidden (l : d≤k) : Limited d m Visible (history k true) (history k false) w := by
  intro E a b c r t f p o
  have j : Limited d m Visible (table k true) (table k false) w := by
    apply HistoryDeep.hidden <;> (try simp [left]) <;> omega
  exact via (equiv _ _ _ a (sep b) b _ o) (j _ a (sep b) (sep c) r t f p o)
    (equiv _ _ _ a (sep c) c _ o)

theorem pair (k : Nat) (on : Bool) :
    Best (history k on) [0,1] 2 (left k on+(k+1)) :=
  best (mixedLaw.mp (by decide)) (HistoryDeep.pair ..)

#print axioms equiv
#print axioms sep
#print axioms via
#print axioms hidden
#print axioms pair
end HistoryDeepGraph
end Envelope
