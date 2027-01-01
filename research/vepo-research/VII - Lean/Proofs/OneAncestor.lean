import MaxCover
namespace Envelope
namespace MaxKey
open Arms Copies
variable {H : Row} {I : Nat → Prop} {w u v : Word} {x y b c k : Nat}

theorem join : Common H (u++v) c ↔ Common H u c ∧ Common H v c := by
  constructor
  · exact fun h => ⟨fun _ m => h _ (List.mem_append_left _ m),
      fun _ m => h _ (List.mem_append_right _ m)⟩
  rintro ⟨a,t⟩ z m
  exact (List.mem_append.mp m).elim (a z) (t z)

theorem loses (p : Picks H u b) :
    ¬ Picks H (u++v) b ↔ (∃ x ∈ v, ¬ Reach H x b) ∨
      ∃ c, Common H u c ∧ Common H v c ∧ cost H v c + need H u b c ≤ cost H v b := by
  have len := p.1
  have base := ((pick len).mp p).1
  rw [pick (by simp;omega)]
  constructor
  · intro no
    by_cases e : ∃ x ∈ v, ¬ Reach H x b
    · exact .inl e
    right
    apply Classical.byContradiction
    intro neg
    apply no
    refine ⟨join.mpr ⟨base,fun z m => Classical.byContradiction (fun g => e ⟨z,m,g⟩)⟩,?_⟩
    intro c h
    obtain ⟨s,t⟩ := join.mp h
    have l := positive p s
    have z : ¬ cost H v c + need H u b c ≤ cost H v b := fun g => neg ⟨c,s,t,g⟩
    rw [added,added]
    unfold Before
    unfold need at l z
    split at l <;> split at z <;> omega
  rintro (⟨z,m,t⟩|⟨c,s,t,g⟩) ⟨a,q⟩
  · exact t ((join.mp a).2 z m)
  have h := q c (join.mpr ⟨s,t⟩)
  rw [added,added] at h
  unfold Before at h
  have l := positive p s
  unfold need at l g
  split at l <;> split at g <;> omega

theorem onePrice (p : Picks H u b) (pos : 0 < k) :
    ¬ Picks H (u++List.replicate k x) b ↔ ¬ Reach H x b ∨
      ∃ c, Common H u c ∧ Reach H x c ∧ need H u b c ≤ k * gain H b c x := by
  rw [loses p]
  have commonEq (i) : Common H (List.replicate k x) i ↔ Reach H x i := by
    simp [Common,List.mem_replicate,Nat.ne_of_gt pos]
  simp [commonEq,many,gain,Nat.mul_sub,List.mem_replicate,Nat.ne_of_gt pos]
  apply or_congr_right
  constructor
  · rintro ⟨c,s,t,h⟩
    exact ⟨c,s,t,by omega⟩
  rintro ⟨c,s,t,h⟩
  have := positive p s
  exact ⟨c,s,t,by omega⟩

theorem oneLoss (p : Picks H u b) (l : v.length ≤ k) (no : ¬ Picks H (u++v) b) :
    ∃ x ∈ v, ¬ Picks H (u++List.replicate k x) b := by
  have nv : v ≠ [] := by intro e;subst v;exact no (by simpa using p)
  have pos := Nat.lt_of_lt_of_le (List.length_pos_iff.mpr nv) l
  rcases (loses p).mp no with ⟨x,m,t⟩|⟨c,a,h,g⟩
  · exact ⟨x,m,(onePrice p pos).mpr (.inl t)⟩
  let xs := v.map (gain H b c)
  have e : xs ≠ [] := by simp [xs,nv]
  obtain ⟨x,m,t⟩ := List.mem_map.mp (List.max_mem e)
  have mx : ∀ y ∈ v, gain H b c y ≤ gain H b c x := by
    intro y i
    rw [t]
    exact List.le_max_of_mem (List.mem_map.mpr ⟨y,i,rfl⟩)
  have z := aggregate (fun _ r => r) mx
  have := Nat.mul_le_mul_right (gain H b c x) l
  exact ⟨x,m,(onePrice p pos).mpr (.inr ⟨c,a,h x m,by omega⟩)⟩

def Break (H : Row) (I : Nat → Prop) (u : Word) (b k : Nat) :=
  ∃ w, Class H I u w ∧ w.length ≤ u.length+k ∧ ¬ Picks H w b

theorem compress (cov : Covers H I u) (o : Over I u) (f : Free H u) (p : Picks H u b) :
    Break H I u b k ↔ ∃ x, Admits H I u x ∧ ¬ Picks H (u++List.replicate k x) b := by
  constructor
  · rintro ⟨w,a,l,no⟩
    obtain ⟨v,t⟩ := (members a).exists_perm_append
    have e := t.length_eq
    rw [List.length_append] at e
    obtain ⟨x,m,q⟩ := oneLoss (v:=v) (k:=k) p (by omega) (fun r => no (permPick t |>.mpr r))
    exact ⟨x,cov w a _ (t.mem_iff.mpr (List.mem_append_right _ m)),q⟩
  rintro ⟨x,m,q⟩
  exact ⟨_,extendMax f o (fun y h => (List.mem_replicate.mp h).2.symm ▸ m),by simp,q⟩

#print axioms oneLoss
#print axioms compress
end MaxKey
end Envelope
