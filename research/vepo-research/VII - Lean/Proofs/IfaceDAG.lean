import IfaceLift
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

open Rewire Rewire.Geometry CoverDAG

def Graphs (k : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) (E F : Graph) B, Fits k I → Box I E B → Box I F B → DAG E → DAG F →
    Agree Q I (row I E) (row I F) → Agree P I (row I E) (row I F)

def Cuts (k : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) (E F : Graph) B x y, Fits k I → Box I E B → Box I F B →
    DAG E → DAG F → Deletes I E F x y →
    (∀ i j, I i → I j → (Reach (row I E) i j ↔ i=j)) →
    Leaves.ReachEq I (row I E) (row I F) →
    Agree Q I (row I E) (row I F) → Agree P I (row I E) (row I F)

theorem graphsOf (d : Within k Q P) : Graphs k Q P :=
  fun I _ _ B a h g _ _ =>
    d I _ _ B a (cut h) (cut g) (Rewire.units _ _) (Rewire.units _ _)

theorem cutsOf (d : Graphs k Q P) : Cuts k Q P :=
  fun I E F B _ _ a h g s t _ _ _ => d I E F B a h g s t

theorem pair (h : Targets k P v) (p : a∈v) : ¬Pass P v a :=
  fun t => (emitted h.1 p).mp t (subsetTarget h)

theorem fromCuts (c : Cuts k Q P) : CoversAt k Q P := by
  intro w t
  obtain ⟨a,p,_⟩ := t.1
  apply Classical.byContradiction
  intro z
  exact pair t p (c (members w) _ _ _ _ _ (capLaw.mpr t.2.1)
    (finite w a true) (finite w a false) (dag w a true) (dag w a false)
    (edge p) (fun _ _ x y => visible w a true x y) (reachEq w a) ((emitted t.1 p).mpr z))

theorem exactLaw : Within k Q P ↔ CoversAt k Q P :=
  ⟨fun t => fromCuts (cutsOf (graphsOf t)),lift⟩

#print axioms pair
#print axioms fromCuts
#print axioms exactLaw
end HistoryInterface
end Envelope
