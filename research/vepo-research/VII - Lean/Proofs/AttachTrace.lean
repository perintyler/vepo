import AttachStem
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

theorem trace (h : Bound I H B) (ia : I a)
    (p : Path (wired I B s a) H x c n) (v : Vis I (original I B s a) x) :
    Path (original I B s a) H x c n ∨
      ∃ k, Path (original I B s a) H x (B+s) k ∧
        ((B≤c ∧ c<B+s ∧ k<n) ∨ (c<B ∧ k+s+1≤n)) := by
  induction p with
  | old t => exact .inl (.old t)
  | self f =>
    exact .inl (.self (v.resolve_left (fun t => (sep h late).1 _ t f)))
  | @step x y c n f m p ih =>
    have z := v.resolve_left (fun t => (sep h late).1 _ t f)
    have yx := high z
    by_cases t : x=B+s
    · have w := stem h ia (late _ f) (by omega) (Path.step f m p)
      exact .inr ⟨0,by rw [←t];exact .self z,by omega⟩
    have e : y∈(original I B s a).parents x := by
      simpa [wired,show ¬x≤B+s by omega] using m
    obtain ⟨rank,d⟩ := (lawful (s:=s) (raiseBound h (Nat.le_add_right B s)) ia).2
    have a' : Vis I (original I B s a) y := (d x z y e).imp_right And.left
    rcases ih a' with u|⟨k,u,b⟩
    · exact .inl (.step z e u)
    exact .inr ⟨_,.step z e u,by omega⟩

theorem low (h : Bound I H B) (ia : I a) (f : (original I B s a).fresh x)
    (z : x≠B+s) (b : c<B) (p : Path (wired I B s a) H x c n) :
    1≤n ∧ (Path (original I B s a) H x c n ∨ s+2≤n) := by
  have l := high f
  have u : 1≤n := by
    rcases (branch (sep h late) (Or.inr f)).mp p with e|⟨_,_,_,_,e⟩ <;> omega
  refine ⟨u,?_⟩
  rcases trace h ia p (Or.inr f) with t|⟨k,y,r⟩
  · exact Or.inl t
  rcases (branch (apart (raiseBound h (Nat.le_add_right B s))) f).mp y with e|⟨_,_,_,_,e⟩ <;> omega

#print axioms trace
end Attached
end Envelope
