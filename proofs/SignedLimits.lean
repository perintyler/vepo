import SignedRecover
import CapTie
namespace Envelope
namespace SignedFace
open Copies MaxKey Residual Cells
variable {I : Nat → Prop} {H G : Row} {s u v w r t : Word} {i j : Nat} {n : Int}

open Duel.Data Capping Atomic

def EligibleFace (H : Row) (s u v : Word) (i : Nat) (n : Int) :=
  Copies.Common H s i ∧ val H u v i = n ∧
    ∀ j, Copies.Common H s j → n ≤ val H u v j

def extra (b : Bool) := row [3] trio (lone 0 b)

theorem extraCost (h : Copies.Common (extra true) [3] i) :
    val (extra true) [] [3] i = if i=0 then -1 else 0 := by
  have a := (shortest (h 3 (by simp))).1
  simp [extra,row,Duel.Data.restrict,trio,lone] at a
  rcases a.1 with rfl|rfl|rfl <;> simp at a <;> simp [val,cost,extra,trio,← a]

theorem unrestricted : Pure (Duel.Data.visible [3]) (extra false) (extra true) ∧
    EligibleFace (extra true) [3] [] [3] 0 (-1) ∧
    ¬ EligibleFace (extra false) [3] [] [3] 0 (-1) := by
  have c : Copies.Common (extra true) [3] 0 := by
    simp [Copies.Common,Reach,extra,row,Duel.Data.restrict,lone,trio]
  refine ⟨(Edits.law.mp (extraSame 0)).2,⟨c,extraCost c,fun d m => ?_⟩,fun h => ?_⟩
  · rw [extraCost m]
    split <;> omega
  have t := h.1 3 (by simp)
  simp [extra,row,Reach,Duel.Data.restrict,lone,trio] at t

def solo (i : Nat) : Row := fun x j m => x=3 ∧ j=i ∧ m=0

theorem single (i : Nat) : Best (solo i) [3,3] i 0 := by
  constructor
  · simp [Sum,solo]
  intro j n s
  simp [Sum,solo] at s
  unfold Before
  omega

theorem zero (s u v : Word) (i : Nat) (o : Over (Duel.Data.visible [3]) s)
    (x : u ⊆ s) (y : v ⊆ s) :
    (∃ j, Face (Duel.Data.visible [3]) (solo i) s u v j n) ↔ n=0 := by
  have z (w : Word) (h : w ⊆ s) (d : Nat) (f : Present (Duel.Data.visible [3]) (solo i) s d) :
      cost (solo i) w d = 0 := by
    induction w with
    | nil => rfl
    | cons k w ih =>
      have t : dist (solo i) k d = 0 := (shortest (reached (f k (h (by simp))))).1.2.2
      have r := ih (fun _ m => h (List.mem_cons_of_mem _ m))
      change dist (solo i) k d + cost (solo i) w d = 0
      rw [r,t]
  have g (d : Nat) (f : Present (Duel.Data.visible [3]) (solo i) s d) :
      val (solo i) u v d = 0 := by simp [val,z u x d f,z v y d f]
  constructor
  · rintro ⟨j,f,e,_⟩
    exact e.symm.trans (g j f)
  rintro rfl
  have t : Present (Duel.Data.visible [3]) (solo i) s i := by
    intro k m
    have r := o k m
    simp [Duel.Data.visible] at r
    exact ⟨[3,3],by simp [Over,Duel.Data.visible],by simp [r],by decide,_,single i⟩
  exact ⟨i,t,g i t,fun d f => by simp [g d f]⟩

theorem labels : ¬ Pure (Duel.Data.visible [3]) (solo 0) (solo 1) := by
  intro h
  have z := ((h [3,3] (by simp [Over,Duel.Data.visible]) (by decide) 0 0).mp (single 0)).1
  simp [Sum,solo] at z

#print axioms unrestricted
#print axioms zero
#print axioms labels
end SignedFace
end Envelope
