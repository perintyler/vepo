import AttachBypass
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

theorem improved (h : Bound I H B) (ia : I a) (o : Over (terminal I B s a) w)
    (l : 0<w.length) (t : Sum (Path (original I B s a) H) w (B+s) (w.length+s)) :
    Improves (Path (wired I B s a) H) (Path (original I B s a) H) w := by
  intro c n u
  by_cases b : c<B
  · rcases (cheap h ia o b u).2 with y|y
    · exact ⟨_,_,y,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
    exact ⟨_,_,t,Or.inl y⟩
  by_cases d : c<B+s
  · obtain ⟨k,r,z⟩ := bypass h ia o (by omega) d u
    exact ⟨_,_,r,Or.inl (by omega)⟩
  exact ⟨_,_,above h ia o (by omega) u,Or.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem unchanged (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w ≠ []) :
    Exact (Path (wired I B s a) H) (Path (original I B s a) H) (test (B+s) s w) := by
  have r : Sum (Path (original I B s a) H) (test (B+s) s w) (B+s)
      ((test (B+s) s w).length+s) :=
    (probeSum (raiseBound h (Nat.le_add_right B s)) ia o ne).mpr (Or.inl ⟨rfl,by simp [test]⟩)
  have u := improved h ia (sources o) (by simp [test]) r
  have v : Improves (Path (original I B s a) H) (Path (wired I B s a) H)
      (test (B+s) s w) := fun _ _ t => ⟨_,_,retain t,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
  exact fun _ _ => ⟨transfer u v,transfer v u⟩

theorem wiredThreshold (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w ≠ []) (b : c<B) :
    Picks (Path (wired I B s a) H) (test (B+s) s w) c ↔
      ∃ m, Best H (a::w) c m ∧ m≤s := by
  rw [←threshold (s:=s) (raiseBound h (Nat.le_add_right B s)) ia o ne
    (show c<B+s by omega)]
  exact and_congr_right fun _ => exists_congr (unchanged h ia o ne c)

#print axioms unchanged
#print axioms wiredThreshold
end Attached
end Envelope
