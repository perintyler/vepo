import SeedIndexed
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

open Stop.Sharp Stop.Many
variable {target : I → Int} {b : Nat}

theorem repeated (xs : List X) (x : X) (seeds : List Z) (est : List X → Z → Y)
    (p : Y → Prop) :
    3*add seeds (fun z => error p (est [x] z))≤failures (x::x::x::xs) 1 seeds est p := by
  rw [failures,← Mean.multiply]
  apply weaker
  intro z _
  have h := positive (draws xs 1)
    (f:=fun l => error p (est l z)) (fun _ => by unfold error;split <;> decide)
  rw [factor] at h ⊢
  simp only [draws,add] at *
  omega

theorem obstruction {u v : Int} {ys : List X} {x : X}
    {est : List X → Z → Int × Int} (t : seeds.length=3)
    (m : xs.length=2) (l : ys.length=2) (g : 5*u<3*v)
    (p : succeeds (x::x::x::xs) 1 seeds est u) (q : succeeds (x::x::x::ys) 1 seeds est v) :
    False := by
  have a := repeated xs x seeds est (quarter u)
  have b := repeated ys x seeds est (quarter v)
  have h := weaker (xs:=seeds) (f:=fun _ => 1)
    (g:=fun z => error (quarter u) (est [x] z)+error (quarter v) (est [x] z)) (by
      intro z _
      unfold error
      split <;> split <;> first | decide | exact False.elim (separated g _ (by assumption) (by assumption)))
  rw [addBoth,constant,t] at h
  simp only [succeeds,t,List.length_cons,m,l,Int.pow_one] at p q
  omega

#print axioms obstruction
end Seed
end Hall
end Occupancy
