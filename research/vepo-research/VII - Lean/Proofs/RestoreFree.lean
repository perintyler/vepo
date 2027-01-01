import RestoreAverage
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

theorem necessary (q : 0<D) (h : loose is obs key D) : universal is obs key := by
  obtain ⟨row,d,p⟩ := h
  intro js m Y v c t
  obtain ⟨base⟩ := v
  let f := sampleRule row t base
  let a := fun n => risk obs js c (f n ∘ key)
  obtain ⟨n,b⟩ := minimize (List.range D) a 0
  have r : (D:Int)*a n≤add (List.range D) a := by
    have k := weaker (xs:=List.range D) (f:=fun _ => a n) (g:=a) b
    rw [constant,List.length_range] at k
    exact k
  have e : add (List.range D) a=D*risk obs js c t := by
    unfold a risk
    rw [exchange,← Mean.multiply]
    exact addExt (fun _ w => sameLaw d p (m w) t base _)
  rw [e] at r
  exact ⟨f n,Int.le_of_mul_le_mul_left r (by omega : 0<(D:Int))⟩

theorem freeLaw [DecidableEq X] [DecidableEq K] :
    (∃ D, 0<D ∧ loose is obs key D) ↔ universal is obs key := by
  constructor
  · rintro ⟨D,q,h⟩
    exact necessary q h
  intro p
  exact ⟨_,costPos _ _ _,relax (least p).1⟩

#print axioms freeLaw
end Restore
end Posterior
end Occupancy
