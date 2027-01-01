import ForkBalance
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Prune Attached Routed
variable {T : Nat} {H : Row}

def bridge (T : Nat) : Extension where
  fresh x := T≤x ∧ x≤T+6
  parents x := if x=T+6 then [T+1,T+5] else if x=T+1 then [1]
    else if x≤T+2 then [0] else [x-1]

def leaves (T : Nat) : Word := [T,T+6]

theorem good (b : 2≤B) (u : B≤T) : Allowed (visible ports) B (bridge T) (leaves T) := by
  refine ⟨⟨⟨T+7,by simp [bridge];omega⟩,id,?_⟩,fun _ f => Nat.le_trans u f.1,?_,?_,?_,?_,by simp [leaves]⟩
  · simp [bridge,ports,visible];grind
  · intro x _
    simp [bridge];repeat' first | split | simp
  · intro x _
    simp [bridge];repeat' first | split | simp
  · simp [Over,leaves,fringe,bridge];grind
  simp [leaves]

theorem island (b : 2≤B) (u : B≤T) (h : Bound (visible ports) H B)
    (p : Path (bridge T) H x c n) (v : B≤c) :
    T≤c ∧ c≤x ∧ (x≤T+5 → c=T+1 → x=T+1) ∧ (c=T → x=T) := by
  induction p with
  | old t => have := (h.row _ _ _ t).2;omega
  | self t => simp [bridge] at t;omega
  | step f w _ ih =>
    simp [bridge] at f w
    grind

theorem safe (b : 2≤B) (u : B≤T) (h : Bound (visible ports) H B) :
    Clean (bridge T) H := by
  intro x _
  simp only [bridge]
  split
  · constructor
    · simp
    intro y i z j ne
    rintro ⟨n,p⟩
    simp at i j
    have := island b u h p (by omega)
    omega
  split
  · simp
  split <;> simp

theorem noHigh (b : 2≤B) (u : B≤T) (h : Bound (visible ports) H B)
    (p : Sum (Path (bridge T) H) (leaves T) c n) : c<B := by
  obtain ⟨_,_,a,⟨_,_,z,_⟩,_⟩ := p
  apply Nat.lt_of_not_ge
  intro v
  have := island b u h a v
  have := island b u h z v
  omega

#print axioms good
#print axioms safe
#print axioms noHigh
end ForkTests
end Envelope
