import PowerDraws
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

namespace Powers
variable {us : List X} {js : List I}

variable [DecidableEq X]

def count (obs : I → List X) (n : Nat) : List I → List X → Int
  | [],_ => 0
  | i::js,us =>
    let vs := cap us (obs i)
    ((vs.length:Int)^n+count obs n js us)-count obs n js vs

def anyHit (obs : I → List X) (n : Nat) (js : List I) (l : List X) :=
  ∃ i∈js, l∈draws (obs i) n

theorem filterDraw (d : us.Nodup) (xs : List X) (f : List X → Int) (n : Nat) :
    add (draws (cap us xs) n) f=
    add (draws us n) (fun l => if l∈draws xs n then f l else 0) := by
  have p : cap us xs⊆us := fun _ m => (List.mem_filter.mp m).1
  have s : draws (cap us xs) n⊆draws us n := by
    intro l m
    exact drawn.mpr ⟨(drawn.mp m).1,(drawn.mp m).2.trans p⟩
  have z : (cap us xs).Nodup := List.Pairwise.filter _ d
  rw [subsetAdd (drawUnique z _) (drawUnique d _) s]
  apply addExt
  intro l m
  by_cases u : l∈draws xs n
  · rw [ite_eq_left ((capLaw m).mpr u),ite_eq_left u]
  rw [ite_eq_right (mt (capLaw m).mp u),ite_eq_right u]

theorem countLaw (d : us.Nodup) (obs : I → List X) (n : Nat) (js : List I) :
    count obs n js us=add (draws us n) (fun l => bit (anyHit obs n js l)) := by
  induction js generalizing us with
  | nil => simp [count,anyHit,bit,constant]
  | cons i js ih =>
    have z : (cap us (obs i)).Nodup := List.Pairwise.filter _ d
    simp only [count]
    rw [ih d,ih z,← population,filterDraw d,filterDraw d,
      ← addBoth,← addSub]
    apply addExt
    intro l _
    have e : anyHit obs n (i::js) l ↔ l∈draws (obs i) n ∨ anyHit obs n js l := by
      simp [anyHit]
    by_cases a : l∈draws (obs i) n <;> simp [e,a,bit]

#print axioms countLaw
end Powers
end Seed
end Hall
end Occupancy
