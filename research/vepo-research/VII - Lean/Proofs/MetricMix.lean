import MetricSeries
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

def Mix (ids : Word) (B : Nat) (A C V : Winners.Table) :=
  ∀ i∈ids, ∀ j<B, V i j=A i j ∨ V i j=C i j

abbrev Fits (ids : Word) (B : Nat) (T V : Winners.Table) :=
  Metric ids B V ∧ Edits.Same ids (List.range B) T V

theorem connectMix (h : ∀ V, Mix ids B A C V → Fits ids B T V) :
    Series ids B (Metric ids B) A C := by
  let f := patch A C
  have good (ds) : Fits ids B T (f ds) := by
    apply h
    intro i _ j _
    unfold f patch
    split <;> simp
  have path (ds) : Series ids B (Metric ids B) A (f ds) := by
    induction ds with
    | nil =>
      exact .rest (h A (fun _ _ _ _ => .inl rfl)).1 (good _).1
        (fun _ _ => by simp [f,patchAt])
    | cons d ds ih =>
      refine .join ih ?_
      by_cases u : Agree ids (List.range B) (f ds) (f (d::ds))
      · exact .rest (good _).1 (good _).1 u
      have v (c : Cell) (_ : InBox ids (List.range B) c) (e : c≠d) :
          get (f ds) c=get (f (d::ds)) c := by simp [f,patchAt,e]
      have z : InBox ids (List.range B) d ∧ get (f ds) d≠get (f (d::ds)) d := by
        apply Classical.byContradiction
        intro g
        apply u
        intro c m
        by_cases e : c=d
        · subst c;exact Classical.byContradiction (fun t => g ⟨m,t⟩)
        exact v c m e
      exact .edit (good _).1 (good _).1
        ⟨Edits.trans (Edits.symm (good _).2) (good _).2,z.1,z.2,v⟩
  refine .join (path (diffs ids (List.range B) A C))
    (.rest (good _).1 (h C (fun _ _ _ _ => .inr rfl)).1 ?_)
  intro c m
  simp [f,patchAt,diffLaw,m]

#print axioms connectMix
end Geometry
end Rewire
end Envelope
