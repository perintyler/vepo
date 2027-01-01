import TripleFamily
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

namespace Triple
open Transition

open Case

open BinaryMenu

theorem inverse {f : Nat → Y} (h : Embeds f) : ∃ g : Y → Nat, ∀ x, g (f x)=x := by
  let g := fun y => if t : ∃ x, f x=y then Classical.choose t else 0
  refine ⟨g,fun x => ?_⟩
  have t : ∃ z, f z=f x := ⟨x,rfl⟩
  unfold g
  rw [dite_eq_left t]
  exact (h _ _).mp (Classical.choose_spec t)

theorem reflected [DecidableEq Y] {f : Nat → Y} {g : Y → Nat}
    {us : List Nat} {est : List (Record Nat) → Z → Int × Int}
    (h : Embeds f) (k : ∀ x, g (f x)=x)
    (t : succeeds (report us) n seeds est (gain us b)) :
    succeeds (report (us.map f)) n seeds (adapt g est) (gain (us.map f) b) := by
  have m (l : List (Record Nat)) : (l.map (recode f)).map (recode g)=l := by
    induction l with
    | nil => rfl
    | cons x l ih => rw [List.map_cons,List.map_cons,ih];simp [recode,k]
  rw [recoded h,Rare.mapGain h]
  unfold succeeds failures at *
  simpa only [mapDraw,adapt,m,List.length_map] using t

theorem transport [DecidableEq Y] {f : Nat → Y} (h : Embeds f) (is : List Case) (n : Nat) :
    works (fun i => (words i).map f) is n ↔ works words is n := by
  obtain ⟨g,k⟩ := inverse h
  constructor
  · rintro ⟨Z,s,a,p,e⟩
    exact ⟨Z,s,adapt f a,p,fun i m => Transition.simulate h (e i m)⟩
  rintro ⟨Z,s,a,p,e⟩
  exact ⟨Z,s,adapt g a,p,fun i m => reflected h k (e i m)⟩

#print axioms transport
end Triple
end Many

end Stop
end Marginal
end Occupancy
