import PairConfidence
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

theorem permSolve {us vs : List X} (e : xs.Perm us) (h : ys.Perm vs) :
    solves xs ys a c n r d ↔ solves us vs a c n r d := by
  simp only [solves,volume,failures,e.length_eq,h.length_eq,permDraws e,permDraws h]

theorem freeDraw (p : ok y) (q : 0≤r) (xs : List X) (n : Nat) (d : Int) :
    d*failures xs n [()] (fun _ _ => y) ok≤r*volume xs [()] n := by
  simpa [failures,add,volume,error,p,constant] using
    Int.mul_nonneg q (Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=n))

theorem fixedDecision [DecidableEq X] (h : balanced xs ys) (e : xs.length=ys.length)
    (p : a y) (q : c z) (w : 0≤r) (m : 0<d) :
    solves xs ys a c n r d ↔ (∃ x, a x ∧ c x) ∨
      d*((overlap xs ys).length:Int)^n≤2*r*(xs.length:Int)^n := by
  by_cases b : ∃ x, a x ∧ c x
  · obtain ⟨x,i,j⟩ := b
    exact iff_of_true ⟨_,[()],fun _ _ => x,by decide,freeDraw i w xs n d,
      freeDraw j w ys n d⟩ (Or.inl ⟨x,i,j⟩)
  obtain ⟨f,g,s,u,v⟩ := decompose h y z
  have k := f.length_eq
  have l := g.length_eq
  rw [List.length_append] at k l
  rw [← permSolve f g,fixedPair (by omega) s u v (fun i j t => b ⟨i,j,t⟩)
    p q m,f.length_eq,or_iff_right b]

#print axioms fixedDecision
end Sharp

end Stop
end Marginal
end Occupancy
