import ForkBridge
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Prune Attached Routed
variable {T : Nat} {H : Row}

theorem toZero (b : 2≤T) (p : Path (bridge T) (row i) x 0 n) :
    (x=0 ∧ n=0) ∨ (x=T ∧ n=1) ∨ (T+2≤x ∧ x≤T+6 ∧ n+T+1=x) := by
  generalize hz : 0 = z at p
  induction p with
  | old v =>
    cases v.2 with
    | start => omega
    | step t w => have := stepEnd (.step t w);omega
  | self t => simp [bridge] at t;omega
  | step f w _ ih =>
    simp [bridge] at f w
    grind

theorem baselineOnly (b : 2≤T) (p : Path (bridge T) (row 0) T c n) :
    c=T ∨ c=0 := by
  cases p with
  | old v => have := v.1;simp at this;omega
  | self => omega
  | step _ w h =>
    simp [bridge] at w
    subst_vars
    cases h with
    | old v =>
      have t : Walk [] 0 c _ := v.2
      cases t with
      | start => omega
      | step _ r => contradiction
    | self f => simp [bridge] at f;omega
    | step f => simp [bridge] at f;omega

theorem six : Sum (Path (bridge T) (row 0)) (leaves T) 0 6 := by
  have a : Path (bridge T) (row 0) 0 0 0 := .old ⟨by simp,.start⟩
  have y : Path (bridge T) (row 0) T 0 1 :=
    .step (by simp [bridge]) (by simp [bridge]) a
  have z : Path (bridge T) (row 0) (T+2) 0 1 :=
    .step (by simp [bridge]) (by simp [bridge]) a
  have w : Path (bridge T) (row 0) (T+3) 0 2 :=
    .step (by simp [bridge]) (by simp [bridge]) z
  have v : Path (bridge T) (row 0) (T+4) 0 3 :=
    .step (by simp [bridge]) (by simp [bridge]) w
  have r : Path (bridge T) (row 0) (T+5) 0 4 :=
    .step (by simp [bridge]) (by simp [bridge]) v
  exact ⟨1,5,y,⟨5,0,.step (by simp [bridge]) (by simp [bridge]) r,rfl,rfl⟩,rfl⟩

theorem five (a : 2≤i) : Sum (Path (bridge T) (row i)) (leaves T) i 5 := by
  have u : Path (bridge T) (row i) 0 i 1 :=
    .old ⟨by simp,.step .start (by simp [base,show i≠0 by omega,Panel.fork])⟩
  have v : Path (bridge T) (row i) 1 i 1 :=
    .old ⟨by simp,.step .start (by simp [base,show i≠0 by omega,Panel.fork])⟩
  have w : Path (bridge T) (row i) (T+1) i 2 :=
    .step (by simp [bridge]) (by simp [bridge]) v
  exact ⟨2,3,.step (by simp [bridge]) (by simp [bridge]) u,
    ⟨3,0,.step (by simp [bridge]) (by simp [bridge]) w,rfl,rfl⟩,rfl⟩

#print axioms toZero
#print axioms six
#print axioms five
end ForkTests
end Envelope
