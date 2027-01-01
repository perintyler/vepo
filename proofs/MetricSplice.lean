import MetricWidth
import FloodSolve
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
open Atomic
variable {ts : Word}

theorem visibleCost (h : Metric ids B T) (g : Metric ids B U)
    (p : Edits.Same ids (List.range B) T U) (v : i∈ids) (w : j∈ids)
    (e : T i j=some d) : U i j=some d := by
  have l := h.inside j w
  have y := detect (unitsInput h) (show visible ids j from w) (dataLaw.mpr ⟨v,l,e⟩)
  obtain ⟨a,n,b⟩ := y
  have o : Over (visible ids) (i::List.replicate (d+1) j) := by
    intro x t
    simp [List.mem_replicate] at t
    rcases t with rfl|rfl <;> assumption
  have cost (A : Winners.Table) (s : Metric ids B A)
      (t : Best (input ids B A) (i::List.replicate (d+1) j) j n) :
      A i j=some n := by
    obtain ⟨x,y,q,_,z⟩ := t.1
    have r := t.2 j x ⟨x,0,q,repeated (unitsInput s) w _,rfl⟩
    unfold Before at r
    have u : x=n := by omega
    exact u ▸ (dataLaw.mp q).2.2
  have eq := Option.some.inj (e.symm.trans (cost T h b))
  exact (cost U g (((Edits.law.mp p).2 _ o a j n).mp b)).trans (congrArg some eq.symm)

theorem fixedVisible (h : Metric ids B T) (g : Metric ids B U)
    (p : Edits.Same ids (List.range B) T U) : Held ids T U := by
  intro i a j b
  cases e : T i j with
  | some d => exact (visibleCost h g p a b e).symm
  | none =>
    cases f : U i j with
    | none => rfl
    | some d => exact e.symm.trans (visibleCost g h (Edits.symm p) a b f)

theorem splice (h : Metric ids B T) (g : Metric ids B U)
    (p : Edits.Same ids (List.range B) T U) (ts : Word) :
    Metric ids B (Atomic.select T U ts) := by
  have a := fixedVisible h g p
  refine ⟨h.inside,?_,?_,?_⟩
  · intro i v;simp [Atomic.select,h.self i v,g.self i v]
  · intro i v j w e
    unfold Atomic.select at e
    split at e
    · exact g.zero _ v _ w e
    exact h.zero _ v _ w e
  intro i v j w k z d n e u
  have t : T i j=some d := by simpa [Atomic.select,← a _ v _ w] using e
  by_cases b : k∈ts
  · simp [Atomic.select,b] at u ⊢
    exact g.tri _ v _ w _ z d n ((a _ v _ w).symm.trans t) u
  simp [Atomic.select,b] at u ⊢
  exact h.tri _ v _ w _ z d n t u

#print axioms fixedVisible
#print axioms splice
end Width
end Geometry
end Rewire
end Envelope
