import ForkSingle
import RetryTree
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Transcript
variable {Q : Type} {f : Nat → Q → Bool} {xs : Word} {t : Tree Q Bool Nat}

def Sparse (xs : Word) (f : Nat → Q → Bool) :=
  ∀ q, ∃ i, ∀ a∈xs, a≠i → ∀ b∈xs, b≠i → f a q=f b q

theorem lower (d : xs.Nodup) (s : Sparse xs f)
    (ok : ∀ i∈xs, readout (f i) t=i ∧ (trace (f i) t).length≤k) :
    xs.length≤k+1 := by
  induction t generalizing xs k with
  | stop y =>
    have h : xs ⊆ [y] := fun _ m => List.mem_singleton.mpr (ok _ m).1.symm
    exact Nat.le_trans (d.length_le_of_subset h) (by simp)
  | ask q next ih =>
    obtain ⟨z,r⟩ := s q
    let ys := xs.erase z
    have l : xs.length ≤ ys.length+1 := by
      unfold ys
      rw [List.length_erase]
      split <;> omega
    by_cases v : ys=[]
    · rw [v] at l;simp at l;omega
    obtain ⟨a,m⟩ := List.exists_mem_of_ne_nil ys v
    have u : ys ⊆ xs := List.erase_subset
    have ne : ∀ i∈ys, i≠z := by
      rintro _ h rfl
      exact d.not_mem_erase h
    have b := (ok a (u m)).2
    rw [trace,List.length_cons] at b
    have sub : Sparse ys f := by
      intro y
      obtain ⟨w,g⟩ := s y
      exact ⟨w,fun i e t j p => g i (u e) t j (u p)⟩
    have g : ∀ i∈ys, readout (f i) (next (f a q))=i ∧
        (trace (f i) (next (f a q))).length≤k-1 := by
      intro i w
      have t := ok i (u w)
      rw [readout,trace,List.length_cons,r i (u w) (ne i w) a (u m) (ne a m)] at t
      exact ⟨t.1,by omega⟩
    have := ih _ (d.erase z) sub g
    unfold ys at *
    omega

def Possible (xs : Word) (f : Nat → Q → Bool) (e k : Nat) :=
  ∃ u, ∀ i∈xs, Retry.Robust (f i) i u e k

theorem erased (d : xs.Nodup) (s : Sparse xs f) (h : 2≤xs.length)
    (v : Possible xs f e k) : xs.length-1+e≤k := by
  obtain ⟨u,g⟩ := v
  have := lower d s (t:=Retry.burn e u) (fun i m => Retry.first (g i m))
  omega

#print axioms lower
#print axioms erased
end ForkTests
end Envelope
