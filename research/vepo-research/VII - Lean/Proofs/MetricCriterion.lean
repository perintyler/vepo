import MetricRoof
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

theorem ascend (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U)
    (v : Compatible ids B T U) : Series ids B (Metric ids B) T (roof T U) := by
  apply monotoneSeries
  refine ⟨h,roofMetric h g,fun i a j b => (roofEq (held h g p i a j b)).symm,?_,?_,?_⟩
  · intro i _ j _
    unfold roof
    cases T i j <;> cases U i j <;> simp [slowerMax,Later] <;> omega
  · rintro ⟨i,j⟩ m
    exact (roofEq (show T i j=U i j from p.2 _ m)).symm
  intro i a t j b
  have e := v _ a t _ b
  unfold roof
  cases x : T i j <;> cases y : U i j <;> simp [x,y,slowerMax] at *

theorem criterion (h : Metric ids B T) (g : Metric ids B U) :
    Series ids B (Metric ids B) T U ↔ EquivData ids B T U ∧ Compatible ids B T U := by
  refine ⟨fun s => ⟨forgetSeries s,obstacle s⟩,?_⟩
  rintro ⟨p,v⟩
  have w : Compatible ids B U T :=
    fun i a t j b => (v i a ((tiedLaw (held h g p) a).mpr t) j b).symm
  have z := ascend g h (flipData p) w
  rw [roofSymm] at z
  exact .join (ascend h g p v) (backwards z)

theorem antiTransfer (a : Anti ids T) (v : Held ids T U) : Anti ids U :=
  fun i p j q d n s t => a i p j q d n ((v i p j q).trans s) ((v j q i p).trans t)

theorem dagSeries (p : Series ids B (Metric ids B) T U) (a : Anti ids T) :
    Series ids B (fun V => Metric ids B V ∧ Anti ids V) T U := by
  induction p with
  | rest h g e =>
    exact .rest ⟨h,a⟩ ⟨g,antiTransfer a (fun i p j q =>
      e (i,j) ⟨p,List.mem_range.mpr (h.inside j q)⟩)⟩ e
  | edit h g e =>
    exact .edit ⟨h,a⟩ ⟨g,antiTransfer a (held h g ⟨e.1,Edits.frozen e⟩)⟩ e
  | join _ _ b c => exact .join (b a) (c (validEnds (b a)).2.2)

theorem acyclicCriterion (h : Metric ids B T) (g : Metric ids B U) (a : Anti ids T) :
    Series ids B (fun V => Metric ids B V ∧ Anti ids V) T U ↔ EquivData ids B T U := by
  refine ⟨forgetSeries,fun p => dagSeries ((criterion h g).mpr ⟨p,?_⟩) a⟩
  rintro i u ⟨j,v,z,r,s⟩
  obtain ⟨_,b⟩ := Option.isSome_iff_exists.mp r
  obtain ⟨_,c⟩ := Option.isSome_iff_exists.mp s
  exact False.elim (z (a _ u _ v _ _ b c))

#print axioms criterion
#print axioms acyclicCriterion
end Geometry
end Rewire
end Envelope
