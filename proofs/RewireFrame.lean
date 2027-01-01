import RewireHub
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}
variable {t : Nat}

def span (B : Nat) := B*(B-1)
def frame (ids : Word) (B : Nat) (f : Nat → Word) (t x : Nat) :=
  (if x+span B<t then [] else f x) ++
  (if x<t then hub ids B f x else [])

abbrev stage (ids : Word) (B : Nat) (f : Nat → Word) (t : Nat) :=
  arcs (frame ids B f t)

theorem atStage (h : Box (visible ids) (arcs f) B) :
    stage ids B f t x y ↔
    (t≤x+span B ∧ arcs f x y) ∨ (x<t ∧ canon ids B f x y) := by
  rw [← hubLaw h]
  simp only [stage,arcs,frame,List.mem_append]
  split <;> split <;> simp_all <;> omega

theorem endTime (B : Nat) : B+span B=B*B := square B

theorem first (ids B f) : stage ids B f 0=arcs f := by
  funext x y
  simp [stage,arcs,frame]

theorem last (h : Box (visible ids) (arcs f) B) : stage ids B f (B*B)=canon ids B f := by
  funext x y
  apply propext
  rw [atStage h,← endTime]
  constructor
  · rintro (⟨u,p⟩|⟨_,p⟩)
    · have := (h.2 _ _ p).1
      omega
    exact p
  intro p
  have a : x<span B := outgoing (boundedBook h h rfl).1 p
  exact .inr ⟨by omega,p⟩

theorem above (h : Box (visible ids) (arcs f) B) :
    Sub (stage ids B f t) (union (arcs f) (canon ids B f)) := by
  intro x y r
  rcases (atStage h).mp r with ⟨_,p⟩|⟨_,p⟩
  · exact .inl p
  exact .inr p

theorem below (h : Box (visible ids) (arcs f) B) :
    Sub (arcs f) (stage ids B f t) ∨ Sub (canon ids B f) (stage ids B f t) := by
  by_cases e : t≤span B
  · exact .inl fun _ _ p => (atStage h).mpr (.inl ⟨by omega,p⟩)
  right
  intro x y p
  have a : x<span B := outgoing (boundedBook h h rfl).1 p
  exact (atStage h).mpr (.inr ⟨by omega,p⟩)

theorem changes (h : Box (visible ids) (arcs f) B) (t : Nat) :
    One (stage ids B f t) (stage ids B f (t+1)) (if t<span B then t else t-span B) := by
  intro x u y
  rw [atStage h,atStage h]
  have v : canon ids B f x y → x<span B := fun p => outgoing (boundedBook h h rfl).1 p
  split at u <;> by_cases c : canon ids B f x y <;>
    by_cases e : arcs f x y <;> simp only [c,e] <;> first | omega | grind

#print axioms changes
end Planner
end Rewire
end Envelope
