import Spots
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

open Classical

structure Closed (s : Frame I) (ps : List (I → I)) : Prop where
  live : ps ≠ []
  once : ps.Nodup
  moves : ∀ p∈ps, rearranges s p
  comp : ∀ p∈ps, ∀ r∈ps, p ∘ r ∈ ps

variable {s : Frame I} {ps : List (I → I)} {r : I → I}

theorem cancel (v : rearranges s r) {x y : I → A} :
    x ∘ r=y ∘ r ↔ x=y := by
  refine ⟨?_,fun h => h ▸ rfl⟩
  intro h
  funext i
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp (List.Perm.subset (List.Perm.symm v) (s.covers i))
  exact congrFun h j

theorem translated (u : Closed s ps) (m : r∈ps) :
    (ps.map (fun p => p ∘ r)).Perm ps := by
  have d : (ps.map (fun p => p ∘ r)).Nodup := by
    apply List.pairwise_map.mpr
    exact u.once.imp (fun e g => e ((cancel (u.moves r m)).mp g))
  have sub : ps.map (fun p => p ∘ r) ⊆ ps := by
    intro f e
    obtain ⟨p,t,rfl⟩ := List.mem_map.mp e
    exact u.comp p t r m
  apply (List.perm_ext_iff_of_nodup d u.once).mpr
  intro f
  refine ⟨fun t => sub t,fun t => ?_⟩
  apply Classical.byContradiction
  intro h
  have b := (List.nodup_cons.mpr ⟨h,d⟩).length_le_of_subset (l₂:=ps)
    (by intro x z; exact (List.mem_cons.mp z).elim (fun e => e ▸ t) (fun a => sub a))
  simp at b; omega

theorem rotate (u : Closed s ps) (m : r∈ps) (x : I → A) :
    ((outputs ps x).map (fun y => y ∘ r)).Perm (outputs ps x) := by
  rw [outputMap,List.map_map]
  have t := (translated u m).map (fun p => x ∘ p)
  rw [List.map_map] at t
  exact t

theorem sameCount (u : Closed s ps) (m : r∈ps) (x : I → A) :
    tally (outputs ps x) (Eq (x ∘ r))=tally (outputs ps x) (Eq x) := by
  unfold tally
  rw [← ((rotate u m x).filter (fun y => decide (x ∘ r=y))).length_eq,
    List.filter_map,List.length_map]
  have e : ((fun y => decide (x ∘ r=y)) ∘ (fun y => y ∘ r))=
      (fun y => decide (x=y)) := by
    funext y
    simp [Function.comp_apply,cancel (u.moves r m)]
  rw [e]

theorem flatGroup (u : Closed s ps) (x : I → A) : Flat (outputs ps x) := by
  intro y a z b
  obtain ⟨p,m,rfl⟩ := point.mp a
  obtain ⟨q,n,rfl⟩ := point.mp b
  exact (sameCount u m x).trans (sameCount u n x).symm
#print axioms flatGroup
end Orbit
end Menus

