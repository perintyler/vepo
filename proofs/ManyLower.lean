import ManyCharge
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Many
open Sharp
variable {I : Type} {is : List I} {tail : I → List X} {accept : I → Y → Prop}
variable {f g c : Int} {estimate : List X → Z → Y}

def fits (is : List I) (obs : I → List X) (accept : I → Y → Prop) (n : Nat) (f g : Int) :=
  ∃ (Z : Type) (seeds : List Z) (estimate : List X → Z → Y), 0<seeds.length ∧
    ∀ i∈is, g*failures (obs i) n seeds estimate (accept i)≤f*volume (obs i) seeds n

theorem necessary (h : spaced is accept c) (q : 0<g)
    (e : ∀ i∈is, (xs++tail i).length=T)
    (w : fits is (fun i => xs++tail i) accept n f g) :
    g*c*(xs.length:Int)^n≤is.length*f*(T:Int)^n := by
  obtain ⟨Z,seeds,est,p,u⟩ := w
  have a := Int.mul_le_mul_of_nonneg_left (charge h xs tail n seeds est) (Int.le_of_lt q)
  have b := weaker (xs:=is)
    (f:=fun i => g*failures (xs++tail i) n seeds est (accept i))
    (g:=fun _ => f*((seeds.length:Int)*(T:Int)^n))
    (by intro i m;have j := u i m;unfold volume at j;rwa [e i m] at j)
  rw [Mean.multiply,constant] at b
  apply Int.le_of_mul_le_mul_left (a:=(seeds.length:Int)) _ (by omega)
  grind

theorem permFits {obs reports : I → List X}
    (h : ∀ i∈is, (obs i).Perm (reports i)) :
    fits is obs accept n f g ↔ fits is reports accept n f g := by
  unfold fits
  have r (Z : Type) (s : List Z) (a : List X → Z → Y) (i : I) (m : i∈is) :
      failures (obs i) n s a (accept i)=failures (reports i) n s a (accept i) := by
    simp only [failures,permDraws (h i m)]
  constructor <;> rintro ⟨Z,s,a,k,l⟩ <;> refine ⟨Z,s,a,k,?_⟩ <;> intro i m
  · have b := l i m;unfold volume at *;rwa [r Z s a i m,(h i m).length_eq] at b
  rw [r Z s a i m,volume,(h i m).length_eq]
  exact l i m

#print axioms necessary
#print axioms permFits
end Many

end Stop
end Marginal
end Occupancy
