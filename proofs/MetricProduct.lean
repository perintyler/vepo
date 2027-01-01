import MetricSplice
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

theorem agreeMetric (h : Metric ids B T) (e : Agree ids (List.range B) T U) :
    Metric ids B U := by
  have t (i) (p : i∈ids) (j) (r : j<B) : T i j=U i j := e (i,j) ⟨p,List.mem_range.mpr r⟩
  refine ⟨h.inside,fun i p => (t i p i (h.inside i p)).symm.trans (h.self i p),
    fun i p j q v => h.zero _ p _ q ((t i p j q).trans v),?_⟩
  intro i p j q k z d n a b
  rw [← t i p k z]
  exact h.tri i p j q k z d n ((t _ p _ (h.inside _ q)).trans a) ((t _ q _ z).trans b)

theorem sameBox (h : Metric ids B T) (e : Agree ids (List.range B) T U) :
    Road ids B m T U := by
  refine .move h (agreeMetric h e) (sameAgree e) (Nat.le_trans ?_ (Nat.zero_le _))
  apply (distinct _).length_le_of_subset (l₂:=[])
  intro c r
  exact False.elim ((diffLaw.mp r).2 (e c (diffLaw.mp r).1))

theorem project (w : Road ids B m T U) (h : Metric ids B A)
    (a : Edits.Same ids (List.range B) A T) (j : Nat) :
    Road ids B m (select A T [j]) (select A U [j]) := by
  induction w with
  | move v u p l =>
    have b := Edits.trans a p
    refine .move (splice h v a _) (splice h u b _)
      (Edits.trans (Edits.symm (combine a _)) (combine b _)) (Nat.le_trans ?_ l)
    exact (distinct _).length_le_of_subset (fun _ d => (restrictDiff d).1)
  | join r _ f g => exact .join (f a) (g (Edits.trans a (ends r).2.2))

theorem productLaw (h : Metric ids B T) (g : Metric ids B U)
    (a : Edits.Same ids (List.range B) T U) :
    Road ids B m T U ↔ ∀ j<B, Road ids B m T (select T U [j]) := by
  constructor
  · intro w j _
    have r := project w h (Edits.refl _ _ _) j
    rwa [show select T T [j]=T by funext x y;simp [select]] at r
  intro each
  have build : ∀ s : Word, s ⊆ List.range B → Road ids B m T (select T U s) := by
    intro s
    induction s with
    | nil => exact fun _ => sameBox h (fun _ _ => by simp [Edits.get,select])
    | cons j s ih =>
      intro sub
      have w := ih (fun _ x => sub (List.mem_cons_of_mem _ x))
      have r := project (each j (List.mem_range.mp (sub (by simp)))) (splice h g a s)
        (Edits.symm (ends w).2.2) j
      by_cases e : j ∈ s
      · exact .join w (sameBox (splice h g a s) (fun _ _ => by simp [Edits.get,select];grind))
      refine .join w (.join (sameBox (splice h g a s) ?_) (.join r (sameBox (ends r).2.1 ?_)))
      · intro c _
        by_cases z : c.2=j <;> simp [Edits.get,select,z,e]
      intro c _
      by_cases z : c.2=j <;> simp [Edits.get,select,z]
  exact .join (build (List.range B) (fun _ v => v))
    (sameBox (splice h g a _) (fun _ v => by simp [Edits.get,select,v.2]))

#print axioms productLaw
end Width
end Geometry
end Rewire
end Envelope
