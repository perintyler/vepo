import AttachTrace
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

def terminal (I : Nat → Prop) (B s a : Nat) (x : Nat) :=
  (original I B s a).fresh x ∧ x≠B+s

theorem sources (o : Over I w) : Over (terminal I B s a) (test (B+s) s w) := by
  intro x u
  simp only [test,List.mem_cons,List.mem_map] at u
  rcases u with rfl|⟨z,m,rfl⟩
  · exact ⟨Or.inl (by omega),by omega⟩
  exact ⟨Or.inr ⟨z,o _ m,rfl⟩,by unfold tailID;omega⟩

theorem cheap (h : Bound I H B) (ia : I a) (o : Over (terminal I B s a) w)
    (b : c<B) (t : Sum (Path (wired I B s a) H) w c n) :
    w.length≤n ∧ (Sum (Path (original I B s a) H) w c n ∨ w.length+s<n) := by
  induction w generalizing n with
  | nil => exact ⟨Nat.zero_le _,Or.inl t⟩
  | cons x xs ih =>
    obtain ⟨j,k,u,v,rfl⟩ := t
    have f := o x List.mem_cons_self
    obtain ⟨r,y⟩ := low h ia f.1 f.2 b u
    obtain ⟨l,z⟩ := ih (fun i m => o i (List.mem_cons_of_mem _ m)) v
    rw [List.length_cons]
    refine ⟨by omega,?_⟩
    rcases y with p|p
    · rcases z with q|q
      · exact Or.inl ⟨_,_,p,q,rfl⟩
      omega
    omega

theorem retain (u : Sum (Path (original I B s a) H) w c n) :
    Sum (Path (wired I B s a) H) w c n := by
  induction w generalizing n with
  | nil => exact u
  | cons x xs ih =>
    obtain ⟨j,k,p,t,rfl⟩ := u
    exact ⟨_,_,keep p,ih t,rfl⟩

#print axioms cheap
end Attached
end Envelope
