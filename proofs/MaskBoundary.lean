import MaskAtoms
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

variable {ls rs : List (Feature S)} {x y z : X}

theorem boardGiven (u : x≠y) (p : Span rs a) :
    given (board ls a rs x y) a (pairTest (either x y)) := by
  have h := perGroup.mp (self (pack (board ls a rs x y))) (a,pairTest (atom x))
    (List.mem_append_right _ List.mem_cons_self)
  have v : Span (pack (board ls a rs x y)) (tensor a (test (atom y))) := by
    apply pass _ (scaleRight _ p)
    apply includeAll
    intro g m
    obtain ⟨b,l,rfl⟩ := List.mem_map.mp m
    have n : (b,pairTest (atom y))∈board ls a rs x y := List.mem_append_right _
      (List.mem_cons_of_mem _ (List.mem_map.mpr ⟨_,l,rfl⟩))
    exact List.mem_flatMap.mpr ⟨_,n,List.mem_map.mpr ⟨_,show test (atom y)∈pairTest (atom y)
      by simp [pairTest],rfl⟩⟩
  intro f m
  simp only [pairTest,List.mem_cons,List.not_mem_nil,or_false] at m
  rcases m with rfl|rfl
  · exact h _ List.mem_cons_self
  rw [unionTest u]
  have j : Span (pack (board ls a rs x y)) (tensor a (test (atom x))) := h _ (by simp [pairTest])
  simpa only [expose,Rat.mul_add] using Span.add j v

theorem reject (u : x≠y) (v : x≠z) (w : y≠z) {b : Block X S}
    (m : b∈board ls a rs x y) : ¬covers b.2 (pairTest (either x y)) := by
  obtain ⟨l,r,_⟩ := unfit u v w
  simp only [board,paint,List.mem_append,List.mem_cons,List.mem_map] at m
  rcases m with ⟨_,_,rfl⟩|rfl|⟨_,_,rfl⟩
  · exact r
  · exact l
  exact r

theorem failure (h : a≠(fun _ => 0)) (u : ∀ b∈bs, ¬covers b.2 fs) :
    ¬Span (eligible bs fs) a := by
  intro p
  apply h
  funext s
  apply Classical.byContradiction
  intro v
  obtain ⟨_,m,_⟩ := nonzero p v
  obtain ⟨b,l,_⟩ := List.mem_map.mp m
  obtain ⟨n,r⟩ := List.mem_filter.mp l
  exact u _ n (of_decide_eq_true r)

def uniform (X : Type) (ms : List (Feature S)) :=
  ∀ bs : List (Block X S), masks bs=ms → unital bs →
    ∀ a fs, given bs a fs → (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a

theorem boundary : uniform X ms ↔ tiny X ∨ clearMasks ms := by
  constructor
  · intro r
    apply Classical.byContradiction
    intro g
    have h := conflict (ms:=ms) (fun w => g (Or.inr w))
    have k : ¬tiny X := fun w => g (Or.inl w)
    simp only [tiny,Classical.not_forall,not_or] at k
    obtain ⟨x,y,z,u,v,w⟩ := k
    obtain ⟨ls,a,rs,rfl,b,q⟩ := h
    rcases r _ (boardMasks ls a rs x y) (boardUnit _ _ _ _ _) _ _ (boardGiven u q) with e|e
    · exact (unfit u v w).2.2 (e _ (by simp [pairTest]) x)
    exact failure b (fun _ m => reject u v w m) e
  rintro (u|w) bs rfl l a fs h
  · exact smallCase u l h
  exact (reuseCriterion w).mp h

#print axioms boundary
end Schedule
end Shared
