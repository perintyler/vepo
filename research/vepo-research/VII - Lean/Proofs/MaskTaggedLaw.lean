import MaskTagged
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

variable {groups : List (Group X S)} {g' : Group X S} {bits ls rs : List (S → Bool)}

noncomputable def make (ls : List (S → Bool)) (b : S → Bool) (rs : List (S → Bool))
    (x y : X) : List (Group X S) :=
  ls.map (fun t => (t,[atom y])) ++ (b,[atom x])::rs.map (fun t => (t,[atom y]))

theorem makeLaw (ls : List (S → Bool)) (b : S → Bool) (rs : List (S → Bool)) (x y : X) :
    (make ls b rs x y).map Prod.fst=ls++b::rs ∧ valid (make ls b rs x y) ∧
    fields (make ls b rs x y)=withTruth (board (ls.map test) (test b) (rs.map test) x y) := by
  refine ⟨by simp [make,Function.comp_def],⟨by simp [make],?_⟩,?_⟩
  · intro g m
    simp only [make,List.mem_append,List.mem_map,List.mem_cons] at m
    rcases m with ⟨_,_,rfl⟩|rfl|⟨_,_,rfl⟩ <;> simp
  simp [fields,make,withTruth,board,paint,Function.comp_def,liftGroup,localCols,pairTest]

theorem badTag {x y z : X} {b : S → Bool} (u : x≠y) (v : x≠z) (w : y≠z)
    (h : test b≠(fun _ => 0)) (q : Span (rs.map test) (test b)) :
    ¬precise X (ls++b::rs) := by
  intro p
  obtain ⟨l,m,e⟩ := makeLaw ls b rs x y
  let g : Group X S := (b,[either x y])
  have j := p _ l m g (by simp [g])
  rw [increment m (by simp [g]),e] at j
  have a := boardGiven (ls:=ls.map test) u q
  have t : given (withTruth (board (ls.map test) (test b) (rs.map test) x y)) (test b)
      (pairTest (either x y)) :=
    fun _ n => pass (holds (fun _ k => List.mem_cons_of_mem _ k)) (a _ n)
  exact failure h (fun _ r => rejectAugmented u v w r) (j.mp t)

theorem taggedBoundary [Nonempty X] :
    precise X bits ↔ tiny X ∨ clearMasks (bits.map test) := by
  constructor
  · intro p
    apply Classical.byContradiction
    intro g
    have k : ¬tiny X := fun t => g (Or.inl t)
    simp only [tiny,Classical.not_forall,not_or] at k
    obtain ⟨x,y,z,u,v,w⟩ := k
    obtain ⟨_,_,_,e,h,q⟩ := conflict (ms:=bits.map test) (fun t => g (Or.inr t))
    obtain ⟨ls,tail,rfl,rfl,r⟩ := List.map_eq_append_iff.mp e
    obtain ⟨b,rs,rfl,rfl,rfl⟩ := List.map_eq_cons_iff.mp r
    exact badTag u v w h q p
  rintro a groups rfl v b m
  exact tagCriterion v m a

#print axioms taggedBoundary
end Schedule
end Shared
