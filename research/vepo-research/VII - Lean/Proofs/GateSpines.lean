import GateTable
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

def graph (w : Word) (a : Nat) (on : Bool) :=
  Spine (members w) (gate w a on) (cap w) (levels w)

abbrev history (w : Word) (a : Nat) (on : Bool) :=
  Rewire.row (members w) (graph w a on)

def ceiling (w : Word) := pool (cap w) (levels w)

theorem modelEq (w : Word) (a : Nat) (on : Bool) :
    model w (cap w) (levels w) (sheet w a on)=graph w a on := by
  have d : Data w (cap w) (sheet w a on) = gate w a on := by
    funext i j n
    exact propext data
  unfold model
  rw [d]
  rfl

theorem finite (w : Word) (a : Nat) (on : Bool) :
    Box (members w) (graph w a on) (ceiling w) := by
  rw [← modelEq]
  exact boxed (metric w a on) (size w a on)

theorem dag (w : Word) (a : Nat) (on : Bool) : DAG (graph w a on) := by
  rw [← modelEq]
  exact acyclic (metric w a on) (anti w a on)

theorem equiv (w : Word) (a : Nat) (on : Bool) :
    Substitutable (members w) (gate w a on) (history w a on) := by
  have t := same (metric w a on) (size w a on)
  rw [modelEq,tableRow] at t
  exact t

theorem pure (w : Word) (a : Nat) (on : Bool) :
    Pure (members w) (gate w a on) (history w a on) := by
  have e : cap w≤ceiling w := Nat.le_add_right _ _
  exact (full (raiseBound (bound w a on) e) (cut (finite w a on))
    (unitGate w a on) (Rewire.units _ _)).mp (equiv w a on)

#print axioms finite
#print axioms dag
#print axioms equiv
#print axioms pure
end CoverDAG
end Envelope
