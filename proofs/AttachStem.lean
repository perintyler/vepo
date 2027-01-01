import Attached
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

abbrev original (I : Nat → Prop) (B s a : Nat) := probe I (B+s) s a

theorem keep (p : Path (original I B s a) H x c n) :
    Path (wired I B s a) H x c n := by
  induction p with
  | old t => exact .old t
  | self f => exact .self (Or.inr f)
  | @step x y c n f m _ ih =>
    have b := high f
    have z : x≠B+s := by
      intro e;subst x
      simp [original,probe] at m
    exact .step (Or.inr f) (by simpa [wired,show ¬x≤B+s by omega] using m) ih

theorem stem (h : Bound I H B) (ia : I a) (l : B≤x) (u : x≤B+s)
    (p : Path (wired I B s a) H x c n) :
    (B≤c ∧ c+n=x) ∨ (c<B ∧ x-B+1≤n) := by
  induction x using Nat.strongRecOn generalizing n with
  | ind x ih =>
    rcases (branch (sep h late) (interval l u)).mp p with ⟨rfl,rfl⟩|⟨y,m,k,t,rfl⟩
    · omega
    simp only [wired,ite_eq_left u,List.mem_singleton] at m
    split at m
    · subst y
      have b := (h.row _ _ _ ((fromOld (sep h late) ia).mp t)).2
      omega
    have := ih y (by omega) (by omega) (by omega) t
    omega

#print axioms stem
end Attached
end Envelope
