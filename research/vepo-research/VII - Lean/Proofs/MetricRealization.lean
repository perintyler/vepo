import MetricObserver
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}

def Faithful (ids : Word) (B : Nat) (T : Winners.Table) (E : Graph) :=
  Planner.Realizes ids B E T ∧ (∃ K, Box (visible ids) E K) ∧
    Substitutable (visible ids) (input ids B T) (Rewire.row (visible ids) E)

theorem realization (s : ∀ i∈ids, i<B) :
    (∃ E, Faithful ids B T E) ↔ Metric ids B T := by
  refine ⟨fun ⟨_,v⟩ => necessary s v.1,fun h => ?_⟩
  obtain ⟨L,t⟩ := limit h
  exact ⟨_,represents h t,⟨_,boxed h t⟩,same h t⟩

theorem dagRealization (s : ∀ i∈ids, i<B) :
    (∃ E, Faithful ids B T E ∧ DAG E) ↔ Metric ids B T ∧ Anti ids T := by
  refine ⟨fun ⟨_,v,g⟩ => ⟨necessary s v.1,antiOfDAG s v.1 g⟩,?_⟩
  rintro ⟨h,g⟩
  obtain ⟨L,t⟩ := limit h
  exact ⟨_,⟨represents h t,⟨_,boxed h t⟩,same h t⟩,acyclic h g⟩

#print axioms realization
#print axioms dagRealization
end Geometry
end Rewire
end Envelope
