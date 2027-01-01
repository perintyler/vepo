import RewirePlanner
import CellCover
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}

def hit (ids : Word) (B : Nat) (f : Nat → Word) (i j d : Nat) : Bool :=
  let T := table B f
  let ts := List.range B
  decide (i ∈ Cells.activeInputs Guarded.localQuery (Duel.Data.restrict ts T) ids ts j) &&
    decide (T i j=some d)

theorem hitLaw (h : Box (visible ids) (arcs f) B) :
    hit ids B f i j d=true ↔ Marks (visible ids) (arcs f) i j d := by
  rw [markLaw h]
  simp only [hit,Bool.and_eq_true,decide_eq_true_eq]
  exact and_congr (Cells.usedLaw Guarded.verified Duel.Data.valid Duel.Data.listedData) Iff.rfl

def hub (ids : Word) (B : Nat) (f : Nat → Word) (x : Nat) : Word :=
  let i := x%B
  let a := x/B
  (if i∈ids ∧ a<B-1 then [slot B i (a+1)] else []) ++
    (List.range B).filter (fun j => hit ids B f i j (a+1))

abbrev canon (ids : Word) (B : Nat) (f : Nat → Word) :=
  Spine (visible ids) (Marks (visible ids) (arcs f)) B (B-1)

theorem hubLaw (h : Box (visible ids) (arcs f) B) :
    arcs (hub ids B f)=canon ids B f := by
  funext x y
  apply propext
  have e : slot B (x%B) (x/B)=x := Nat.mod_add_div x B
  constructor
  · intro p
    simp only [arcs,hub,List.mem_append,List.mem_filter,hitLaw h] at p
    rcases p with u|⟨_,u⟩
    · split at u
      · rename_i a
        obtain rfl := List.mem_singleton.mp u
        exact Eq.mp (congrArg (fun i => canon ids B f i (slot B (x%B) (x/B+1))) e)
          (.next a.1 a.2)
      simp at u
    exact Eq.mp (congrArg (fun i => canon ids B f i y) e) (.exit u)
  intro p
  cases p with
  | @next i a v z =>
    obtain ⟨r,t⟩ := slotLaw (h.1 _ v) a
    have m : i∈ids := v
    simp [arcs,hub,r,t,z,m]
  | @exit i a j m =>
    obtain ⟨_,p,q⟩ := boundedMark h m
    obtain ⟨r,t⟩ := slotLaw p a
    exact List.mem_append.mpr (.inr (List.mem_filter.mpr
      ⟨List.mem_range.mpr q,(hitLaw h).mpr (by rw [r,t];exact m)⟩))

#print axioms hubLaw
end Planner
end Rewire
end Envelope
