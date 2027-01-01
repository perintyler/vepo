import Envelope
namespace Envelope
namespace Prune
variable {I : Nat → Prop} {E F : Extension} {H : Row} {w : Word} {c n : Nat}

structure Sub (F E : Extension) : Prop where
  same : F.fresh = E.fresh
  edges : ∀ x, ∀ y ∈ F.parents x, y ∈ E.parents x

theorem legal (p : Sub F E) (l : Legal I E) : Legal I F := by
  obtain ⟨⟨b,h⟩,r,t⟩ := l
  unfold Legal
  rw [p.same]
  exact ⟨⟨b,h⟩,r,fun x f y m => t x f y (p.edges x y m)⟩

theorem back {x} (p : Sub F E) (h : Path F H x c n) : Path E H x c n := by
  induction h with
  | old a => exact .old a
  | self a => exact .self (p.same ▸ a)
  | step a e _ t => exact .step (p.same ▸ a) (p.edges _ _ e) t

theorem backward (p : Sub F E) : Improves (Path F H) (Path E H) w := by
  intro d m t
  refine ⟨d,m,?_,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
  induction w generalizing m with
  | nil => exact t
  | cons x xs ih =>
    obtain ⟨a,b,u,v,e⟩ := t
    exact ⟨a,b,back p u,ih b v,e⟩

/-- A fixed target has a single routing decision per vertex, even
    when a vertex serves arbitrarily many occurrences. -/
def Routes (E : Extension) (H : Row) (c x : Nat) (ys : List Nat) :=
  ∀ y ∈ E.parents x, ∀ m, Path E H y c m →
    ∃ z ∈ ys, ∃ k, Path E H z c k ∧ k ≤ m

theorem select (E : Extension) (H : Row) (c x : Nat) :
    ∃ ys : List Nat, ys.length ≤ 1 ∧ (∀ y ∈ ys, y ∈ E.parents x) ∧ Routes E H c x ys := by
  by_cases h : ∃ m, ∃ y ∈ E.parents x, Path E H y c m
  · obtain ⟨k,⟨z,hz,t⟩,lo⟩ := least h
    exact ⟨[z],by simp,by simpa using hz,fun y a m b => ⟨z,by simp,k,t,lo m ⟨y,a,b⟩⟩⟩
  · exact ⟨[],by simp,by simp,fun y a m b => False.elim (h ⟨m,y,a,b⟩)⟩

theorem short (p : Sub F E) (r : ∀ x, Routes E H c x (F.parents x))
    {x} (h : Path E H x c n) : ∃ k, Path F H x c k ∧ k ≤ n := by
  induction n using Nat.strongRecOn generalizing x with
  | ind n ih =>
    cases h with
    | old a => exact ⟨_,.old a,Nat.le_refl _⟩
    | self a => exact ⟨_,.self (p.same.symm ▸ a),Nat.le_refl _⟩
    | step f a t =>
      obtain ⟨z,m,k,q,l⟩ := r _ _ a _ t
      obtain ⟨j,b,u⟩ := ih k (by omega) q
      exact ⟨_,.step (p.same.symm ▸ f) m b,by omega⟩

theorem sumShort (p : Sub F E) (r : ∀ x, Routes E H c x (F.parents x))
    (h : Sum (Path E H) w c n) : ∃ k, Sum (Path F H) w c k ∧ k ≤ n := by
  induction w generalizing n with
  | nil => exact ⟨_,h,Nat.le_refl _⟩
  | cons x xs ih =>
    obtain ⟨a,b,u,v,e⟩ := h
    obtain ⟨j,s,hj⟩ := short p r u
    obtain ⟨k,t,hk⟩ := ih v
    exact ⟨j+k,⟨j,k,s,t,rfl⟩,by omega⟩

theorem pickTarget (E : Extension) (H : Row) (w : Word) :
    ∃ c, ∀ d n, Sum (Path E H) w d n → ∃ m, Best (Path E H) w c m := by
  by_cases h : ∃ d n, Sum (Path E H) w d n
  · obtain ⟨_,_,s⟩ := h
    obtain ⟨c,m,t⟩ := attain s
    exact ⟨c,fun _ _ _ => ⟨m,t⟩⟩
  · exact ⟨0,fun d n a => False.elim (h ⟨d,n,a⟩)⟩

theorem single (E : Extension) (H : Row) (w : Word) :
    ∃ f : Nat → List Nat, (∀ x, (f x).length ≤ 1) ∧
      (∀ x, ∀ y ∈ f x, y ∈ E.parents x) ∧
      ∀ F, Sub F E → (∀ x, ∀ y ∈ f x, y ∈ F.parents x) →
        Exact (Path E H) (Path F H) w := by
  obtain ⟨c,t⟩ := pickTarget E H w
  have a := fun x => Classical.choose_spec (select E H c x)
  refine ⟨fun x => Classical.choose (select E H c x),fun x => (a x).1,
    fun x => (a x).2.1,fun F p keep => ?_⟩
  have r : ∀ x, Routes E H c x (F.parents x) := by
    intro x y m k h
    obtain ⟨z,g,v,b⟩ := (a x).2.2 y m k h
    exact ⟨z,keep x z g,v,b⟩
  have fwd : Improves (Path E H) (Path F H) w := by
    intro d n h
    obtain ⟨m,b⟩ := t d n h
    obtain ⟨k,s,u⟩ := sumShort p r b.1
    have := b.2 d n h
    exact ⟨c,k,s,by unfold Before at *; omega⟩
  exact fun _ _ => ⟨transfer fwd (backward p),transfer (backward p) fwd⟩

abbrev Task := Row × Word

theorem many (E : Extension) (jobs : List Task) :
    ∃ F, Sub F E ∧ (∀ x, (F.parents x).length ≤ jobs.length) ∧
      ∀ G, Sub G E → (∀ x, ∀ y ∈ F.parents x, y ∈ G.parents x) →
        ∀ t ∈ jobs, Exact (Path E t.1) (Path G t.1) t.2 := by
  induction jobs with
  | nil => exact ⟨⟨E.fresh,fun _ => []⟩,⟨rfl,by simp⟩,by simp,by simp⟩
  | cons a as ih =>
    obtain ⟨F,p,b,r⟩ := ih
    obtain ⟨f,l,s,k⟩ := single E a.1 a.2
    refine ⟨⟨E.fresh,fun x => f x ++ F.parents x⟩,⟨rfl,?_⟩,?_,?_⟩
    · intro x y m
      exact (List.mem_append.mp m).elim (s x y) (p.edges x y)
    · intro x
      simp only [List.length_append,List.length_cons]
      have := b x
      have := l x
      omega
    · intro G q h t m
      rcases List.mem_cons.mp m with rfl|m
      · exact k G q (fun x y e => h x y (List.mem_append_left _ e))
      · exact r G q (fun x y e => h x y (List.mem_append_right _ e)) t m

theorem compress (E : Extension) (jobs : List Task) :
    ∃ F, Sub F E ∧ (∀ x, (F.parents x).length ≤ jobs.length) ∧
       ∀ t ∈ jobs, Exact (Path E t.1) (Path F t.1) t.2 := by
  obtain ⟨F,p,b,h⟩ := many E jobs
  exact ⟨F,p,b,h F p (fun _ _ m => m)⟩

#print axioms compress
end Prune
end Envelope
