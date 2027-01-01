import ArmLength
namespace Envelope
namespace Arms

variable {d e c n m x : Nat} {w : Word} {E : Extension}

theorem side (p : Path E (arms d) x c n) (nc : c ≠ 2) :
    c < 2 ∨ E.fresh c := by
  induction p with
  | old h =>
    have := h.2.resolve_right (fun t => nc t.1)
    exact .inl (this.1.symm ▸ h.1)
  | self h => exact .inr h
  | step _ _ _ ih => exact ih nc

theorem compareOne (a : 0 < d) (l : Legal tips E) (s : Separate tips (arms d) E)
    (f : Size E (d+1)) (nc : c ≠ 2)
    (p : Path E (arms d) x c n) (q : Path E (arms d) x 2 m) :
    n ≤ m ∧ (E.fresh c → n < m) := by
  obtain ⟨xs,u,g⟩ := f
  obtain ⟨b,r⟩ := countPath l s nc p xs g
  have v := price s q rfl
  by_cases h : E.fresh x
  · have := v.2 h
    exact ⟨by omega,fun y => by have := r y;omega⟩
  cases p with
  | old t =>
    have z := t.2.resolve_right (fun e => nc e.1)
    exact ⟨by omega,fun _ => by omega⟩
  | self | step => contradiction

theorem prefer (a : 0 < d) (l : Legal tips E) (s : Separate tips (arms d) E)
    (f : Size E (d+1)) (nc : c ≠ 2) (len : 0 < w.length)
    (p : Sum (Path E (arms d)) w c n) (q : Sum (Path E (arms d)) w 2 m) :
    n < m ∨ n=m ∧ c<2 := by
  induction w generalizing n m with
  | nil => simp at len
  | cons x w ih =>
    obtain ⟨i,j,u,v,rfl⟩ := p
    obtain ⟨b,k,r,t,rfl⟩ := q
    have z := compareOne a l s f nc u r
    have le : j ≤ k := by
      cases w with
      | nil => simp [Sum] at v t;omega
      | cons => have := ih (by simp) v t;omega
    rcases side u nc with h|h
    · omega
    · have := z.2 h
      omega

theorem fixed (nc : c ≠ 2) (p : Sum (Path E (arms d)) w c n) :
    Sum (Path E (arms e)) w c n := by
  induction w generalizing n with
  | nil => exact p
  | cons _ _ ih =>
    obtain ⟨i,j,u,v,rfl⟩ := p
    exact ⟨i,j,transport nc u,ih v,rfl⟩

theorem feasible (p : Sum (Path E (arms d)) w c n) :
    ∃ m, Sum (Path E (arms e)) w c m := by
  induction w generalizing n with
  | nil => exact ⟨_,p⟩
  | cons _ _ ih =>
    obtain ⟨_,_,u,v,_⟩ := p
    obtain ⟨i,r⟩ := anyDepth (e:=e) u
    obtain ⟨j,t⟩ := ih v
    exact ⟨_,i,j,r,t,rfl⟩

theorem unchanged (a : 0 < d) (b : 0 < e) (l : Legal tips E)
    (s : Separate tips (arms d) E) (t : Separate tips (arms e) E)
    (f : Size E (d+1)) (g : Size E (e+1))
    (p : Picks (Path E (arms d)) w c) : Picks (Path E (arms e)) w c := by
  obtain ⟨len,n,u,v⟩ := p
  by_cases nc : c=2
  · subst c
    obtain ⟨m,r⟩ := feasible (e:=e) u
    obtain ⟨i,z,h⟩ := attain r
    have eq : i=2 := by
      apply Classical.byContradiction
      intro no
      have y := fixed (e:=d) no h.1
      have := prefer a l s f no (by omega) y u
      have opp := v _ _ y
      unfold Before at opp
      omega
    subst i
    exact ⟨len,z,h⟩
  · refine ⟨len,n,fixed nc u,fun i z h => ?_⟩
    by_cases root : i=2
    · subst i
      have := prefer b l t g nc (by omega) (fixed nc u) h
      unfold Before
      omega
    exact v i z (fixed root h)

theorem maximaEq (d e : Nat) (E : Extension) (w : Word) :
    maxima (Path E (arms d)) w = maxima (Path E (arms e)) w := by
  have r : Reach (Path E (arms d)) = Reach (Path E (arms e)) := by
    funext i j
    apply propext
    exact ⟨fun ⟨_,h⟩ => anyDepth h,fun ⟨_,h⟩ => anyDepth h⟩
  classical
  exact congrArg (fun R : Nat → Nat → Prop =>
    w.eraseDups.filter (fun y => decide (∀ x ∈ w, x ≠ y → ¬ R x y))) r

theorem blind (a : 0 < d) (b : 0 < e) (l : Legal tips E)
    (s : Separate tips (arms d) E) (t : Separate tips (arms e) E)
    (f : Size E (d+1)) (g : Size E (e+1)) :
    Same (Path E (arms d)) (Path E (arms e)) w := by
  have both (u : Word) (i : Nat) :
      Picks (Path E (arms d)) u i ↔ Picks (Path E (arms e)) u i :=
    ⟨unchanged a b l s t f g,unchanged b a l t s g f⟩
  have m := maximaEq d e E w
  exact ⟨m,both w,by rw [m];exact both _⟩

#print axioms blind
end Arms
end Envelope
