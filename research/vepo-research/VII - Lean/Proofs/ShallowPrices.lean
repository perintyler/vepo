import ShallowGraph
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}


theorem mask (h : Small d) (o : Over (· < d) w) (e : 0 ∉ w) :
    Common (tiny d true) w 5 ∧ cost (tiny d true) w 5 = w.length := by
  have f (x) (m : x ∈ w) : tiny d true x 5 1 :=
    ⟨o x m,.inr (.inr (.inr (.inr (.inr (.inl ⟨rfl,fun p => e (p ▸ m),rfl⟩)))))⟩
  exact ⟨fun _ m => ⟨_,f _ m⟩,atOne (fun _ m => uniqueToll h (f _ m))⟩

theorem viable (h : Small d) (o : Over (· < d) w) :
    Common (tiny d true) w 0 ∧ Common (tiny d true) w 3 ∧ Common (tiny d true) w 6 := by
  have a (x) (m : x ∈ w) :
      Reach (tiny d true) x 0 ∧ Reach (tiny d true) x 3 ∧ Reach (tiny d true) x 6 := by
    have := o x m
    unfold Small at h
    refine ⟨?_,⟨toll d x,by unfold tiny;grind⟩,
      ⟨if x=0 then 2 else 1,by unfold tiny;grind⟩⟩
    rcases (show x=0 ∨ x=1 ∨ x=2 by omega) with rfl|rfl|rfl
    · exact ⟨0,by simp [tiny];omega⟩
    · exact ⟨2,by simp [tiny];omega⟩
    exact ⟨1,by simp [tiny];omega⟩
  exact ⟨fun _ m => (a _ m).1,fun _ m => (a _ m).2.1,fun _ m => (a _ m).2.2⟩

theorem prices (h : Small d) (o : Over (· < d) w) :
    w.length=w.count 0+w.count 1+w.count 2 ∧
    cost (tiny d true) w 0 = 2*w.count 1 + w.count 2 ∧
    cost (tiny d true) w 3 = w.length+w.count 2+(if d=2 then w.count 1 else 0) ∧
    cost (tiny d true) w 6 = w.length+w.count 0 := by
  induction w with
  | nil => simp [cost]
  | cons x w ih =>
    have t := o x (by simp)
    have l := ih (fun _ m => o _ (List.mem_cons_of_mem _ m))
    have z : dist (tiny d true) x 0 = (if x=0 then 0 else if x=1 then 2 else 1) := by
      apply uniqueToll h
      unfold Small at h
      unfold tiny;grind
    have a : dist (tiny d true) x 3 = toll d x := uniqueToll h (by unfold tiny;grind)
    have b : dist (tiny d true) x 6 = (if x=0 then 2 else 1) :=
      uniqueToll h (by unfold tiny;grind)
    unfold Small at h
    unfold cost at *
    simp only [List.map_cons,List.sum_cons,List.count_cons,List.length_cons,beq_iff_eq,z,a,b]
    unfold toll;grind

theorem need (h : Small d) (o : Over (· < d) w) (t : Picks (tiny d true) w 6) :
    2*d ≤ w.length := by
  obtain ⟨e,a,c,f⟩ := prices h o
  obtain ⟨z,r,_⟩ := viable h o
  have p := ((pick t.1).mp t).2
  have u := p 0 z
  have v := p 3 r
  have b : 0 ∈ w := by
    apply Classical.byContradiction
    intro ne
    have := p 5 (mask h o ne).1
    have := (mask h o ne).2
    unfold Before at *
    omega
  have := List.count_pos_iff.mpr b
  unfold Before at u v
  unfold Small at h
  split at c <;> omega

#print axioms need

end Shallow
end Envelope
