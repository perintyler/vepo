import MetricDeletion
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

theorem monotoneSeries (h : Rise ids B T U) : Series ids B (Metric ids B) T U := by
  have path (r) : Series ids B (Metric ids B) T (prune ids T U (r+1)) := by
    induction r with
    | zero =>
      have z : prune ids T U 0=T := by funext i j;simp [prune]
      have a := connectMix (fun _ => deletion h 0)
      rw [z] at a
      exact a
    | succ r ih => exact .join ih (connectMix (fun _ => deletion h (r+1)))
  obtain ⟨L,l⟩ := limit h.stop
  have a := path ids.length
  have b := climbFinite h l
  refine .join a (.join (.rest (validEnds a).2 (validEnds b).1 ?_) b)
  rintro ⟨i,j⟩ _
  have r : rank ids T i<ids.length+1 := Nat.lt_succ_of_le List.filter_sublist.length_le
  simp only [Edits.get,prune,level,r,true_and]
  cases T i j <;> cases U i j <;> simp [clip]

def slowerMax : Option Nat → Option Nat → Option Nat
  | some a,some b => some (max a b)
  | _,_ => none

def roof (T U : Winners.Table) : Winners.Table := fun i j => slowerMax (T i j) (U i j)

theorem roofEq (p : T i j=U i j) : roof T U i j=T i j := by
  unfold roof
  rw [p]
  cases U i j <;> simp [slowerMax]

theorem roofSymm (T U : Winners.Table) : roof T U=roof U T := by
  funext i j
  unfold roof
  cases T i j <;> cases U i j <;> simp [slowerMax,Nat.max_comm]

theorem roofMetric (h : Metric ids B T) (g : Metric ids B U) : Metric ids B (roof T U) := by
  refine ⟨h.inside,?_,?_,?_⟩
  · intro i p;simp [roof,h.self i p,g.self i p,slowerMax]
  · intro i p j q e
    apply h.zero i p j q
    unfold roof at e
    cases a : T i j <;> cases b : U i j <;> simp [a,b,slowerMax] at e <;> simp [e]
  intro i p j q k z d n a b
  unfold roof at *
  cases l : T i j <;> cases r : U i j <;> simp [l,r,slowerMax] at a
  cases s : T j k <;> cases t : U j k <;> simp [s,t,slowerMax] at b
  obtain ⟨_,x,y⟩ := h.tri i p j q k z _ _ l s
  obtain ⟨_,u,v⟩ := g.tri i p j q k z _ _ r t
  simp [x,u,slowerMax];omega

#print axioms monotoneSeries
#print axioms roofMetric
end Geometry
end Rewire
end Envelope
