import ManyLower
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

def evenGuess (is : List I) (accept : I → Y → Prop) (c : Int) (guesses : List Y) :=
  0<guesses.length ∧ ∀ i∈is,
    (is.length:Int)*add guesses (error (accept i))≤guesses.length*c

def reveals (xs : List X) (tail : I → List X) (is : List I) (accept : I → Y → Prop)
    (tag : X → Option Y) :=
  (∀ x∈xs, tag x=none) ∧ ∀ i∈is, ∃ y, accept i y ∧ ∀ x∈tail i, tag x=some y

theorem sufficient {tag : X → Option Y} {guesses : List Y}
    (p : 0<is.length) (q : 0<g) (e : ∀ i∈is, (xs++tail i).length=T)
    (a : evenGuess is accept c guesses) (v : reveals xs tail is accept tag)
    (w : g*c*(xs.length:Int)^n≤is.length*f*(T:Int)^n) :
    fits is (fun i => xs++tail i) accept n f g := by
  refine ⟨_,guesses,fallback tag,a.1,?_⟩
  intro i m
  obtain ⟨y,h,t⟩ := v.2 i m
  have l : failures (xs++tail i) n guesses (fallback tag) (accept i)=
      (xs.length:Int)^n*add guesses (error (accept i)) := by
    rw [failures,← Mean.multiply]
    exact addExt (fun z _ => missCount v.1 t h z n)
  rw [l,volume,e i m]
  apply Int.le_of_mul_le_mul_left (a:=(is.length:Int)) _ (by omega)
  have := Int.mul_le_mul_of_nonneg_left (a.2 i m)
    (Int.mul_nonneg (Int.le_of_lt q) (Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=n)))
  have := Int.mul_le_mul_of_nonneg_left w (Int.natCast_nonneg guesses.length)
  grind

theorem law {tag : X → Option Y} {guesses : List Y}
    (p : 0<is.length) (q : 0<g) (e : ∀ i∈is, (xs++tail i).length=T)
    (h : spaced is accept c) (a : evenGuess is accept c guesses)
    (v : reveals xs tail is accept tag) :
    fits is (fun i => xs++tail i) accept n f g ↔
      g*c*(xs.length:Int)^n≤is.length*f*(T:Int)^n :=
  ⟨necessary h q e,sufficient p q e a v⟩

#print axioms law
end Many

end Stop
end Marginal
end Occupancy
