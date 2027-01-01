import CountKeys
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

def pair (f : X → K) (g : X → G) (x : X) := (f x,g x)

noncomputable def keys (f : X → K) (xs : List X) : Int := (Cache.pack f xs).length

def Split (f : X → K) (g : X → G) (x y : X) := f x=f y ∧ g x≠g y
def Safe (f : X → K) (g : X → G) (xs : List X) :=
  ∀ x∈xs, ∀ y∈xs, f x=f y → g x=g y

noncomputable def gap (f : X → K) (g : X → G) (xs : List X) :=
  keys (pair f g) xs-keys f xs

open Classical in
theorem bump (x : X) (f : X → K) (xs : List X) :
    keys f (x::xs)=keys f xs+if ∃ y∈xs, f y=f x then 0 else 1 := by
  unfold keys
  rw [Cache.pack]
  dsimp only
  split
  · next h => simp [Cache.mem.mp h]
  · next h => simp [mt Cache.mem.mpr h]

theorem extendsBy (x : X) (xs : List X) (f : X → K) (g : X → G) :
    gap f g (x::xs)=gap f g xs ∨
    (gap f g (x::xs)=gap f g xs+1 ∧ (∃ y∈xs, Split f g x y) ∧ x∉xs) := by
  classical
  unfold gap
  rw [bump,bump]
  by_cases e : ∃ y∈xs, pair f g y=pair f g x
  · obtain ⟨y,m,t⟩ := e
    have h : ∃ y∈xs, f y=f x := ⟨_,m,congrArg Prod.fst t⟩
    left
    simp [h,show ∃ y∈xs, pair f g y=pair f g x from ⟨_,m,t⟩]
  · by_cases h : ∃ y∈xs, f y=f x
    · right
      refine ⟨by simp [e,h]; omega,?_,fun m => e ⟨_,m,rfl⟩⟩
      obtain ⟨y,m,t⟩ := h
      exact ⟨_,m,t.symm,fun u => e ⟨_,m,Prod.ext t u.symm⟩⟩
    · left; simp [e,h]; omega

theorem positive (f : X → K) (g : X → G) (xs : List X) : 0≤gap f g xs := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    rcases extendsBy x xs f g with e|⟨e,_⟩ <;> omega

theorem localLaw : gap f g xs=0 ↔ Safe f g xs := by
  induction xs with
  | nil => simp [gap,keys,Cache.pack,Safe]
  | cons x xs ih =>
    constructor
    · intro z
      have t := positive f g xs
      have l : gap f g xs=0 := by
        rcases extendsBy x xs f g with e|⟨e,_⟩ <;> omega
      have u := ih.mp l
      have step (y) (m : y∈xs) (a : f x=f y) : g x=g y := by
        have b : ∃ y∈xs, f y=f x := ⟨_,m,a.symm⟩
        have e : ∃ y∈xs, pair f g y=pair f g x := by
          apply Classical.byContradiction
          intro no
          unfold gap at z l
          rw [bump,bump] at z
          simp [no,b] at z
          omega
        obtain ⟨w,j,p⟩ := e
        exact (congrArg Prod.snd p).symm.trans
          (u w j y m ((congrArg Prod.fst p).trans a))
      intro y m w n a
      rcases List.mem_cons.mp m with rfl|i <;> rcases List.mem_cons.mp n with rfl|j
      · rfl
      · exact step _ j a
      · exact (step _ i a.symm).symm
      · exact u _ i _ j a
    · intro u
      have t := ih.mpr (fun y m w n => u y (by simp [m]) w (by simp [n]))
      rcases extendsBy x xs f g with e|⟨_,⟨y,m,p,q⟩,_⟩
      · exact e.trans t
      · exact False.elim (q (u x (by simp) y (by simp [m]) p))

#print axioms localLaw
end Refinement
