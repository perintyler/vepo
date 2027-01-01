import Probe
namespace Envelope
variable {I : Nat → Prop} {H G : Row} {B x y c n : Nat} {w : Word} {E : Extension}

def Reach (H : Row) (x y : Nat) := ∃ n, H x y n

structure UnitRows (I : Nat → Prop) (H : Row) : Prop where
  refl : ∀ y, I y → H y y 0
  zero : ∀ y d, H y d 0 → y=d

theorem repeated (r : UnitRows I H) (iy : I y) (k : Nat) :
    Sum H (List.replicate k y) y 0 := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [List.replicate_succ]
    exact ⟨0,0,r.refl y iy,ih,rfl⟩

theorem penalty (r : UnitRows I H) (ne : y ≠ c) (k : Nat)
    (s : Sum H (List.replicate k y) c n) : k ≤ n := by
  induction k generalizing n with
  | zero => omega
  | succ k ih =>
    rw [List.replicate_succ] at s
    obtain ⟨u,v,p,q,t⟩ := s
    have pos : u ≠ 0 := fun eq => ne (r.zero _ _ (eq ▸ p))
    have := ih q
    omega

/-- Any path cost is an upper bound. No shortest-distance witness required. -/
theorem detect (r : UnitRows I H) (iy : I y) (h : H x y n) :
    Picks H (x :: List.replicate (n+1) y) y := by
  have s : Sum H (x :: List.replicate (n+1) y) y n :=
    ⟨n,0,h,repeated r iy _,rfl⟩
  obtain ⟨d,m,t⟩ := attain s
  have lo := t.2 _ _ s
  by_cases e : y = d
  · subst d; exact ⟨by simp,_,t⟩
  obtain ⟨_,_,_,q,z⟩ := t.1
  have := penalty r e _ q
  unfold Before at lo
  omega

theorem reachOfPure (r : UnitRows I H) (p : Pure I H G)
    (ix : I x) (iy : I y) (a : Reach H x y) : Reach G x y := by
  obtain ⟨n,h⟩ := a
  obtain ⟨l,m,t⟩ := detect r iy h
  have o : Over I (x :: List.replicate (n+1) y) := by
    intro z hz
    simp [List.mem_replicate] at hz
    rcases hz with rfl|rfl
    · exact ix
    · exact iy
  obtain ⟨k,_,q,_,_⟩ := ((p _ o l _ _).mp t).1
  exact ⟨k,q⟩

theorem propagate (sh : Separate I H E) (rh : UnitRows I H) (p : Pure I H G)
    (vis : I y ∨ E.fresh y) (a : Reach (Path E H) x y) :
    Reach (Path E G) x y := by
  obtain ⟨n,t⟩ := a
  induction t with
  | old h =>
    obtain ⟨ix,ny⟩ := sh.2 _ _ _ h
    obtain ⟨k,q⟩ := reachOfPure rh p ix (vis.resolve_right ny) ⟨_,h⟩
    exact ⟨k,.old q⟩
  | self f => exact ⟨_,.self f⟩
  | step f m _ ih =>
    obtain ⟨k,q⟩ := ih vis
    exact ⟨_,.step f m q⟩

open Classical in
noncomputable def maxima (H : Row) (w : Word) :=
  w.eraseDups.filter fun y => decide (∀ x ∈ w, x ≠ y → ¬ Reach H x y)

def Same (H G : Row) (w : Word) :=
  maxima H w = maxima G w ∧ (∀ c, Picks H w c ↔ Picks G w c) ∧
    (∀ c, Picks H (maxima H w) c ↔ Picks G (maxima G w) c)

def Substitutable (I : Nat → Prop) (H G : Row) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over (fun x => I x ∨ E.fresh x) w → Same (Path E H) (Path E G) w

theorem full (h : Bound I H B) (g : Bound I G B)
    (rh : UnitRows I H) (rg : UnitRows I G) :
    Substitutable I H G ↔ Pure I H G := by
  constructor
  · intro a
    exact (equivalence h g).mp (fun e l u v w o => (a e l u v w o).2.1)
  · intro p e l u v w o
    have tr := (equivalence h g).mpr p e l u v
    have rev : Pure I G H := fun w' a b i k => (p w' a b i k).symm
    have m : maxima (Path e H) w = maxima (Path e G) w := by
      apply List.filter_congr
      intro y hy
      have oy := o y (List.mem_eraseDups.mp hy)
      have r : ∀ x, Reach (Path e H) x y ↔ Reach (Path e G) x y :=
        fun _ => ⟨propagate u rh p oy,propagate v rg rev oy⟩
      apply Bool.eq_iff_iff.mpr; simp only [decide_eq_true_eq,r]
    refine ⟨m,tr w o,?_⟩
    rw [m]
    apply tr
    intro z hz
    exact o z (List.mem_eraseDups.mp (List.mem_filter.mp hz).1)

/-- No singleton answer. At all other arities absence means infeasibility. -/
theorem absent :
    (¬ ∃ c, Picks H w c) ↔ (w.length < 2 ∨ ¬ ∃ c n, Sum H w c n) := by
  constructor
  · intro h
    by_cases l : w.length < 2
    · exact Or.inl l
    right
    rintro ⟨_,_,s⟩
    obtain ⟨d,m,t⟩ := attain s
    exact h ⟨d,by omega,m,t⟩
  · rintro (l|e) ⟨d,t,m,b⟩
    · omega
    · exact e ⟨d,m,b.1⟩

theorem unique {d m} (b : Best H w c n) (b' : Best H w d m) : c=d ∧ n=m := by
  have u := b.2 _ _ b'.1
  have v := b'.2 _ _ b.1
  unfold Before at *
  omega

#print axioms detect
#print axioms full
#print axioms absent
#print axioms unique
end Envelope
