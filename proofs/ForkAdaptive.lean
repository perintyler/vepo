import ForkQuestion
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Transcript

theorem scan (xs : Word) (a : xs ⊆ List.range' 2 n) :
    ∃ t : Tree (Stable (n+2)) Bool Nat, ∀ i∈labels n, ∀ p : Policies (n+2),
      readout (response p i) t=(if i∈xs then i else 0) ∧
      (trace (response p i) t).length≤xs.length := by
  induction xs with
  | nil => exact ⟨.stop 0,by simp [readout,trace]⟩
  | cons c xs ih =>
    obtain ⟨v,u⟩ := List.mem_range'_1.mp (a List.mem_cons_self)
    obtain ⟨q,_,h⟩ := existsQuestion (n:=n) c v (by omega) 0
    obtain ⟨t,y⟩ := ih (fun _ m => a (List.mem_cons_of_mem _ m))
    refine ⟨.ask q (fun b => if b then .stop c else t),?_⟩
    intro i m p
    obtain ⟨r,b⟩ := y i m p
    rw [readout,trace]
    by_cases j : i=c
    · subst i
      simp [(h c m p).mpr rfl,readout,trace]
    have g := Bool.eq_false_iff.mpr (fun u => j ((h i m p).mp u))
    simp [g,r,b,j]

theorem upper (a : n+e≤k) :
    ∃ t, ∀ p : Policies (n+2), ∀ i∈labels n, Retry.Robust (response p i) i t e k := by
  obtain ⟨t,h⟩ := scan (List.range' 2 n) (List.Subset.refl _)
  refine ⟨Retry.repeatAsk 0 k t,?_⟩
  intro p i m
  obtain ⟨v,b⟩ := h i m p
  have j : readout (response p i) t=i := by
    rw [v]
    split
    · rfl
    rename_i u
    exact ((List.mem_cons.mp m).resolve_right u).symm
  rw [List.length_range'] at b
  have z := Retry.retry 0 t (response p i) k e (by omega)
  rwa [j] at z

theorem exact (p : Policies (n+2)) (h : 0<n) :
    Possible (labels n) (response p) e k ↔ n+e≤k := by
  refine ⟨price h pack (fun _ m => stableBit p m),fun a => ?_⟩
  obtain ⟨t,v⟩ := upper a
  exact ⟨t,v p⟩

#print axioms upper
#print axioms exact
end ForkTests
end Envelope
