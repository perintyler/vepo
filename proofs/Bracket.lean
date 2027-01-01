import Victory
namespace Envelope
namespace Cells
variable {I : Nat → Prop} {H G : Row} {x c n i : Nat} {w : Word}

theorem remove (e : x ∈ w) :
    Sum H w c n ↔ ∃ j k, H x c j ∧ Sum H (w.erase x) c k ∧ n=j+k := by
  induction w generalizing n with
  | nil => simp at e
  | cons y ys ih =>
    by_cases h : y=x
    · subst y; simp only [List.erase_cons_head,Sum]
    have z : x ∈ ys := (List.mem_cons.mp e).resolve_left (Ne.symm h)
    rw [List.erase_cons_tail (by simp [h])]
    constructor
    · rintro ⟨u,v,p,q,a⟩
      obtain ⟨j,k,g,t,b⟩ := (ih z).mp q
      exact ⟨j,u+k,g,⟨u,k,p,t,rfl⟩,by omega⟩
    · rintro ⟨j,_,g,⟨u,k,p,t,b⟩,a⟩
      exact ⟨u,j+k,p,(ih z).mpr ⟨j,k,g,t,rfl⟩,by omega⟩

def minus (w : Word) (x : Nat) := w.erase x ++ w

def Score (H : Row) (w : Word) (n : Nat) := ∃ c, Best H w c n

theorem minScore (a : Score H w n) {m} (s : Sum H w c m) : n ≤ m := by
  obtain ⟨_,b⟩ := a
  have := b.2 c m s
  unfold Before at *
  omega

theorem flank (o : Over I w) (e : x ∈ w) (l : 2 ≤ w.length) :
    Over I (x::w) ∧ 2 ≤ (x::w).length ∧ Over I (minus w x) ∧ 2 ≤ (minus w x).length := by
  refine ⟨?_,by simp; omega,?_,by simp [minus]; omega⟩
  · intro y m
    rcases List.mem_cons.mp m with rfl|m
    · exact o _ e
    · exact o _ m
  · intro y m
    exact o y ((List.mem_append.mp m).elim (List.mem_of_mem_erase) id)

theorem bracket {a b : Nat} (eq : Pure I H G) (o : Over I w) (e : x ∈ w)
    (l : 2 ≤ w.length) (win : Best H w c n) (h : G x c i)
    (lo : ∀ j, G x c j → i ≤ j)
    (p : Score H (x::w) a) (q : Score H (minus w x) b) :
    a ≤ n+i ∧ b+i ≤ n+n := by
  obtain ⟨op,lp,om,lm⟩ := flank o e l
  obtain ⟨u,r⟩ := p
  obtain ⟨v,s⟩ := q
  have t := (eq _ o l c n).mp win
  obtain ⟨j,k,g,f,z⟩ := (remove e).mp t.1
  have b' := minScore ⟨v,(eq _ om lm v b).mp s⟩
    (show Sum G (minus w x) c (k+n) from add.mpr ⟨k,n,f,t.1,rfl⟩)
  have := lo _ g
  exact ⟨minScore ⟨u,(eq _ op lp u a).mp r⟩ ⟨i,n,h,t.1,by omega⟩,by omega⟩

/-- Only candidates common on w need to have a short route at x.
    No bound is needed on the other coordinates or the competing table. -/
theorem ceiling {D : Nat} (eq : Pure I H G) (o : Over I w) (e : x ∈ w)
    (l : 2 ≤ w.length) (win : Best H w c n)
    (cap : ∀ d, Repeated.Common H w d → ∃ j, H x d j ∧ j ≤ D)
    (h : G x c i) (lo : ∀ j, G x c j → i ≤ j) : i ≤ D := by
  obtain ⟨j,k,g,f,_⟩ := (remove e).mp win.1
  obtain ⟨u,a,p⟩ := attain (show Sum H (x::w) c (j+n) from ⟨j,n,g,win.1,rfl⟩)
  obtain ⟨v,b,q⟩ := attain (show Sum H (minus w x) c (k+n) from add.mpr ⟨k,n,f,win.1,rfl⟩)
  have z := bracket eq o e l win h lo ⟨u,p⟩ ⟨v,q⟩
  obtain ⟨r,t,s,y,a'⟩ := add.mp q.1
  obtain ⟨m,j',b'⟩ := cap v (Repeated.feasible.mpr ⟨t,y⟩)
  have one : Sum H w v (m+r) := (remove e).mpr ⟨m,r,j',s,rfl⟩
  have := minScore ⟨c,win⟩ one
  have := minScore ⟨c,win⟩ y
  omega

theorem originalBox {D : Nat} (v : Word) (H : Row)
    (cap : ∀ x ∈ v, ∀ d, Reach H x d → ∃ j, H x d j ∧ j ≤ D)
    (h : normal v H x c i) : i ≤ D := by
  obtain ⟨w,o,⟨l,n,b⟩,e⟩ := h.1
  apply ceiling (valid v H) o e l b _ h
  · exact fun j t => Nat.le_of_eq (h.2.trans t.2.symm)
  · exact fun d a => cap x (o x e) d (a x e)

#print axioms bracket
#print axioms ceiling
#print axioms originalBox
end Cells
end Envelope
