import BridgeSheet
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

def graph (w : Word) (a b : Nat) (on : Bool) :=
  Spine (members w) (table w a b on) (CoverDAG.cap w) (toll w)

abbrev history (w : Word) (a b : Nat) (on : Bool) :=
  Rewire.row (members w) (graph w a b on)

def ceiling (w : Word) := pool (CoverDAG.cap w) (toll w)

theorem modelEq (p : Mark w a b) (on : Bool) :
    model w (CoverDAG.cap w) (toll w) (sheet w a b on)=graph w a b on := by
  unfold model
  rw [data p]
  rfl

theorem finite (p : Mark w a b) (on : Bool) :
    Box (members w) (graph w a b on) (ceiling w) := by
  rw [← modelEq p]
  exact boxed (metric p on) (size p on)

theorem dag (p : Mark w a b) (on : Bool) : DAG (graph w a b on) := by
  rw [← modelEq p]
  exact acyclic (metric p on) (anti p on)

theorem equiv (p : Mark w a b) (on : Bool) :
    Substitutable (members w) (table w a b on) (history w a b on) := by
  have h : input w (CoverDAG.cap w) (sheet w a b on)=table w a b on := by
    rw [← data p (on:=on)]
    funext i j n
    exact propext dataLaw
  have t := Rewire.Geometry.same (metric p on) (size p on)
  rw [modelEq p,h] at t
  exact t

theorem pure (p : Mark w a b) (on : Bool) :
    Pure (members w) (table w a b on) (history w a b on) := by
  have e : CoverDAG.cap w≤ceiling w := Nat.le_add_right _ _
  exact (full (raiseBound (bound p on) e) (cut (finite p on))
    (units w a b on) (Rewire.units _ _)).mp (equiv p on)

#print axioms modelEq
#print axioms finite
#print axioms dag
#print axioms equiv
#print axioms pure
end HistoryBridge
end Envelope
