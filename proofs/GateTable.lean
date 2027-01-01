import GateRows
import MetricRealization
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

open Classical in
noncomputable def sheet (w : Word) (a : Nat) (on : Bool) : Winners.Table :=
  fun x c => if h : ∃ n, gate w a on x c n then some h.choose else none

theorem lookup : sheet w a on x c=some n ↔ gate w a on x c n := by
  unfold sheet
  split
  · rename_i h
    constructor
    · intro e
      exact Option.some.inj e ▸ h.choose_spec
    intro t
    exact congrArg some (functional h.choose_spec t)
  rename_i h
  exact ⟨fun e => by contradiction,fun r => (h ⟨n,r⟩).elim⟩

theorem data : Data w (cap w) (sheet w a on) x c n ↔ gate w a on x c n := by
  rw [Data,lookup]
  exact ⟨fun x => x.2.2,fun r => ⟨r.1.1,((bound w a on).row _ _ _ r).2,r⟩⟩

theorem metric (w : Word) (a : Nat) (on : Bool) : Metric w (cap w) (sheet w a on) := by
  have p := unitGate w a on
  refine ⟨(bound w a on).visible,fun i t => lookup.mpr (p.refl i t),
    fun i _ j _ z => p.zero i j (lookup.mp z),?_⟩
  intro x u y v i _ d n t r
  obtain rfl := selfOnly v (lookup.mp t).1
  exact ⟨n,r,by omega⟩

theorem anti (w : Word) (a : Nat) (on : Bool) : Anti w (sheet w a on) :=
  fun _ _ _ v _ _ t _ => (selfOnly v (lookup.mp t).1).symm

theorem size (w : Word) (a : Nat) (on : Bool) :
    Limit w (cap w) (levels w) (sheet w a on) :=
  fun _ _ _ p => lengthBound (data.mp p)

theorem tableRow (w : Word) (a : Nat) (on : Bool) :
    input w (cap w) (sheet w a on) = gate w a on := by
  funext i j n
  exact propext (dataLaw.trans data)

#print axioms data
#print axioms metric
#print axioms anti
#print axioms size
#print axioms tableRow
end CoverDAG
end Envelope
