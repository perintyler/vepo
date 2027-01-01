import RankedFixed
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Prune Attached Routed
variable {H : Row}

def bridge (a b T k : Nat) : Extension where
  fresh x := T≤x ∧ x≤T+k+3
  parents x := if x=T+k+3 then [T+1,T+k+2] else if x=T+1 then [b]
    else if x≤T+2 then [a] else [x-1]

def tipsAt (T k : Nat) : Word := [T,T+k+3]

theorem good (h : Below I B) (ia : I a) (ib : I b) (u : B≤T) :
    Allowed I B (bridge a b T k) (tipsAt T k) := by
  have := h a ia
  have := h b ib
  refine ⟨⟨⟨T+k+4,by simp [bridge];omega⟩,id,?_⟩,fun _ f => Nat.le_trans u f.1,?_,?_,?_,?_,by simp [tipsAt]⟩
  · simp [bridge];grind
  · intro x _
    simp [bridge];repeat' first | split | simp
  · intro x _
    simp [bridge];repeat' first | split | simp
  · simp [Over,tipsAt,fringe,bridge];grind
  simp [tipsAt];omega

theorem island (ia : I a) (ib : I b) (u : B≤T) (h : Bound I H B)
    (p : Path (bridge a b T k) H x c n) (v : B≤c) :
    T≤c ∧ c≤x ∧ (x≤T+k+2 → c=T+1 → x=T+1) ∧ (c=T → x=T) := by
  have := h.visible a ia
  have := h.visible b ib
  induction p with
  | old t => have := (h.row _ _ _ t).2;omega
  | self t => simp [bridge] at t;omega
  | step f w _ ih =>
    simp [bridge] at f w
    grind

theorem safe (ia : I a) (ib : I b) (u : B≤T) (h : Bound I H B) :
    Clean (bridge a b T k) H := by
  intro x _
  simp only [bridge]
  split
  · constructor
    · simp;omega
    intro y i z j ne
    rintro ⟨n,p⟩
    simp at i j
    have := island ia ib u h p (by omega)
    omega
  split
  · simp
  split <;> simp

theorem low (ia : I a) (ib : I b) (u : B≤T) (h : Bound I H B)
    (p : Sum (Path (bridge a b T k) H) (tipsAt T k) c n) : c<B := by
  obtain ⟨_,_,f,⟨_,_,z,_⟩,_⟩ := p
  apply Nat.lt_of_not_ge
  intro v
  have := island ia ib u h f v
  have := island ia ib u h z v
  omega

#print axioms good
#print axioms safe
#print axioms low
end RankedFork
end Envelope
