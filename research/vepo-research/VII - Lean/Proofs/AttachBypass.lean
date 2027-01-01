import AttachPrice
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

theorem location (h : Bound I H B) (p : Path (original I B s a) H x c n) :
    c<B ∨ B+s≤c := by
  induction p with
  | old t => exact Or.inl (h.row _ _ _ t).2
  | self f => exact Or.inr (high f)
  | step _ _ _ ih => exact ih

theorem bypass (h : Bound I H B) (ia : I a) (o : Over (terminal I B s a) w)
    (b : B≤c) (d : c<B+s)
    (t : Sum (Path (wired I B s a) H) w c n) :
    ∃ k, Sum (Path (original I B s a) H) w (B+s) k ∧ k+w.length≤n := by
  induction w generalizing n with
  | nil => exact ⟨0,rfl,Nat.zero_le _⟩
  | cons x xs ih =>
    obtain ⟨j,k,u,v,rfl⟩ := t
    obtain ⟨l,z,e⟩ := ih (fun i m => o i (List.mem_cons_of_mem _ m)) v
    rcases trace h ia u (Or.inr (o x List.mem_cons_self).1) with p|⟨r,p,a⟩
    · have := location h p;omega
    exact ⟨r+l,⟨_,_,p,z,rfl⟩,by rw [List.length_cons];omega⟩

theorem above (h : Bound I H B) (ia : I a) (o : Over (terminal I B s a) w)
    (b : B+s≤c) (t : Sum (Path (wired I B s a) H) w c n) :
    Sum (Path (original I B s a) H) w c n := by
  induction w generalizing n with
  | nil => exact t
  | cons x xs ih =>
    obtain ⟨j,k,u,v,rfl⟩ := t
    rcases trace h ia u (Or.inr (o x List.mem_cons_self).1) with p|⟨r,p,z⟩
    · exact ⟨_,_,p,ih (fun i m => o i (List.mem_cons_of_mem _ m)) v,rfl⟩
    omega

#print axioms bypass
end Attached
end Envelope
