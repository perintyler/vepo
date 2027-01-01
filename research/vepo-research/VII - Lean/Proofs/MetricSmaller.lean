import MetricDrop
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}

theorem smaller (h : Metric ids B T) (g : Metric ids B U) (p : Held ids T U)
    (s : Lost ids B T U i k) :
    hamming ids (List.range B) (dropGroup ids T i k) U < hamming ids (List.range B) T U := by
  let xs := diffs ids (List.range B) T U
  let ys := diffs ids (List.range B) (dropGroup ids T i k) U
  have sub : ys ⊆ xs := by
    rintro ⟨x,c⟩ t
    obtain ⟨v,e⟩ := diffLaw.mp t
    apply diffLaw.mpr
    refine ⟨v,?_⟩
    change dropGroup ids T i k x c ≠ U x c at e
    unfold dropGroup at e
    split at e
    · rename_i m
      exact False.elim (e (alsoLost h g p s m).2.2.2.symm)
    exact e
  obtain ⟨a,b,u,w⟩ := s
  have y : (i,k)∉ys := by
    intro t
    have z := (diffLaw.mp t).2
    simp [Edits.get,dropGroup,member,a,h.self i a,w] at z
  have x : (i,k)∈xs := by
    apply diffLaw.mpr
    refine ⟨⟨a,List.mem_range.mpr b⟩,?_⟩
    intro t
    rw [show T i k=U i k from t,w] at u
    contradiction
  have d : ys.Nodup := distinct _
  have l : (i,k)::ys ⊆ xs := List.cons_subset.mpr ⟨x,sub⟩
  exact (List.nodup_cons.mpr ⟨y,d⟩).length_le_of_subset l

theorem oneBlock (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U)
    (a : Enough ids B m T U) (s : Minimal ids B T U i k) :
    Road ids B m T (dropGroup ids T i k) := by
  refine .move h (afterDrop h g (held h g p) s) (dropData h g p s.1).1 ?_
  apply Nat.le_trans _ (a _ s.1.1 _ s.1.2.1 (by simp [s.1.2.2.1,s.1.2.2.2]))
  apply (distinct _).length_le_of_subset
  rintro ⟨x,c⟩ d
  have y := (diffLaw.mp d).2
  exact Classical.byContradiction (fun e => by simp [Edits.get,dropGroup,e] at y)

theorem combineData (p : EquivData ids B T U) (q : EquivData ids B U V) : EquivData ids B T V :=
  ⟨Edits.trans p.1 q.1,fun _ t => (p.2 _ t).trans (q.2 _ ((marked p.1).mp t))⟩

theorem residual (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U)
    (a : Enough ids B m T U) (s : Minimal ids B T U i k) :
    Enough ids B m (dropGroup ids T i k) U := by
  intro x b c z e
  rw [← blockEq h.inside (dropData h g p s.1).1 b]
  apply a _ b _ z
  unfold dropGroup at e
  split at e
  · rename_i t
    exact False.elim (e (congrArg Option.isSome (alsoLost h g (held h g p) s.1 t).2.2.2.symm))
  exact e

#print axioms smaller
end Width
end Geometry
end Rewire
end Envelope
