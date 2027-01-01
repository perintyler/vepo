import CapLaw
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

namespace Cap
variable {f g : Int}

theorem permMeets {us : List X} (e : xs.Perm us) :
    meets xs seeds π ok n f g r d ↔ meets us seeds π ok n f g r d := by
  simp only [meets,volume,work,cost,wins,hits,e.length_eq,permDraws e]

theorem permJoint {us vs : List X} (e : xs.Perm us) (h : ys.Perm vs) :
    joint xs ys a c n f g r d ↔ joint us vs a c n f g r d := by
  simp only [joint,permMeets e,permMeets h]

theorem freeMeets (p : ok y) (q : 0≤r) (w : 0≤f) (xs : List X) (n g d) :
    meets xs [()] (fun _ _ => some y) ok n f g r d := by
  have e := halt (P:=fun _ => some y) (l:=[]) (y:=y) xs n ok rfl
  have u := Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=n)
  simpa [meets,volume,wins,work,add,e.1,e.2,delivered,p] using
    And.intro (Int.mul_nonneg w u) (Int.mul_nonneg q u)

theorem criterion [DecidableEq X] (h : balanced xs ys) (e : xs.length=ys.length)
    (l : 0<xs.length) (p : a y) (q : c z) (w : 0≤r) (m : 0<d)
    (v : 0≤f) (i : 2*f<g) :
    joint xs ys a c n f g r d ↔ (∃ x, a x ∧ c x) ∨
      g*((overlap xs ys).length:Int)^n≤2*f*(xs.length:Int)^n ∧
      d*(g-2*f)*xs.length≤g*(privatePart xs ys).length*r := by
  by_cases b : ∃ x, a x ∧ c x
  · obtain ⟨x,j,k⟩ := b
    exact iff_of_true ⟨_,[()],fun _ _ => some x,by decide,freeMeets j w v xs n g d,
      freeMeets k w v ys n g d⟩ (Or.inl ⟨x,j,k⟩)
  obtain ⟨t,j,s,u,o⟩ := decompose h y z
  have k := t.length_eq
  have b0 := j.length_eq
  rw [List.length_append] at k b0
  rw [← permJoint t j,jointLaw (by omega) (by rw [List.length_append];omega)
    s u o (fun x y z => b ⟨x,y,z⟩) p q m v i,t.length_eq,or_iff_right b]

#print axioms criterion
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
