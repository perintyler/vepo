import ReplayOrigin
namespace Envelope
namespace HistoryReplay
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps

open CoverDAG Rewire

def old (v : Word) (on : Bool) := Rewire.row (members v) (printed v (owner v) on)

theorem oldBound (v : Word) (on : Bool) : Bound (members v) (old v on) (ceiling v) := by
  rw [old,printedEq]
  exact cut (finite v (owner v) on)

theorem before (m : Mixed v) :
    Best (old v true) v (center v) (v.length*base v) := by
  rw [old,printedEq]
  apply (CoverDAG.pure v (owner v) true v (fun _ p => p) (HistoryShape.two m) _ _).mp
  rw [start]
  exact hit m

theorem after (m : Mixed v) : ¬Best (old v false) v (center v) n := by
  rw [old,printedEq]
  intro t
  have b := (CoverDAG.pure v (owner v) false v (fun _ p => p) (HistoryShape.two m) _ _).mpr t
  obtain ⟨_,q⟩ := Copies.common b.1 _ (picked m)
  simp [gate] at q

theorem totalCost (w : Word) (k : Nat) : total k (fun _ => k) w=w.length*k := by
  simp [total,List.map_const',List.sum_replicate_nat]

#print axioms oldBound
#print axioms before
#print axioms after
#print axioms totalCost
end HistoryReplay
end Envelope
