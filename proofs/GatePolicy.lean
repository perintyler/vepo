import GateProfile
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

def Tests (Q P : Word → Prop) :=
  ∀ (I : Nat → Prop) (E F : Graph) B x y, Box I E B → Box I F B →
    DAG E → DAG F → Deletes I E F x y →
    (∀ i j, I i → I j → (Reach (Rewire.row I E) i j ↔ i=j)) →
    Leaves.ReachEq I (Rewire.row I E) (Rewire.row I F) →
    Agree Q I (Rewire.row I E) (Rewire.row I F) →
    Agree P I (Rewire.row I E) (Rewire.row I F)

def DAGImplies (Q P : Word → Prop) :=
  ∀ (I : Nat → Prop) (E F : Graph) B, Box I E B → Box I F B → DAG E → DAG F →
    Agree Q I (Rewire.row I E) (Rewire.row I F) →
    Agree P I (Rewire.row I E) (Rewire.row I F)

theorem single (q : Tests Q P) : Covers Q P := by
  intro w m
  have u := m.1
  obtain ⟨a,p,_⟩ := u
  apply Classical.byContradiction
  intro z
  have t := q (members w) _ _ _ _ _ (finite w a true) (finite w a false)
    (dag w a true) (dag w a false) (edge p)
    (fun _ _ x y => visible w a true x y) (reachEq w a) ((detect m.1 p).mpr z)
  apply (detect m.1 p).mp t
  exact ⟨w,m,id,by simp [Ratio]⟩

theorem dagLaw : DAGImplies Q P ↔ Covers Q P := by
  constructor
  · intro r
    exact single (fun I E F B _ _ h g s t _ _ _ => r I E F B h g s t)
  intro r I E F B h g _ _
  exact enoughUnit r I _ _ B (cut h) (cut g) (Rewire.units _ _) (Rewire.units _ _)

theorem law : Tests Q P ↔ Covers Q P := by
  refine ⟨single,fun r I E F B _ _ h g s t _ _ _ => ?_⟩
  exact dagLaw.mpr r I E F B h g s t

#print axioms single
#print axioms dagLaw
#print axioms law
end CoverDAG
end Envelope
