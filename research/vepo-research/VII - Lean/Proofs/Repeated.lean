import Envelope
namespace Envelope
namespace Repeated
variable {H : Row} {v w : Word} {c d x j m : Nat}

def Support (v w : Word) := ∀ x, x ∈ v ↔ x ∈ w
def Common (H : Row) (w : Word) (c : Nat) := ∀ x ∈ w, ∃ n, H x c n
def Cheaper (H : Row) (w : Word) (c d : Nat) :=
  ∀ x ∈ w, ∀ n, H x d n → ∃ i, H x c i ∧ i ≤ n

theorem feasible : Common H w d ↔ ∃ n, Sum H w d n := by
  induction w with
  | nil => exact ⟨fun _ => ⟨0,rfl⟩,fun _ => by simp [Common]⟩
  | cons a as ih =>
    constructor
    · intro h
      obtain ⟨j,p⟩ := h a (by simp)
      obtain ⟨k,q⟩ := ih.mp (fun x z => h x (by simp [z]))
      exact ⟨j+k,j,k,p,q,rfl⟩
    · rintro ⟨_,j,k,p,q,_⟩ x z
      rcases List.mem_cons.mp z with rfl|e
      · exact ⟨j,p⟩
      · exact ih.mpr ⟨k,q⟩ x e

theorem lift (h : Cheaper H w c d) (s : Sum H w d m) :
    ∃ n, Sum H w c n ∧ n ≤ m ∧ (n=m → Cheaper H w d c) := by
  induction w generalizing m with
  | nil => exact ⟨0,rfl,by omega,by simp [Cheaper]⟩
  | cons a as ih =>
    obtain ⟨j,k,p,q,e⟩ := s
    obtain ⟨i,g,z⟩ := h a (by simp) j p
    obtain ⟨u,r,b⟩ := least (p:=H a c) ⟨i,g⟩
    have := b i g
    obtain ⟨n,s,l,v⟩ := ih (fun x y => h x (by simp [y])) q
    refine ⟨u+n,⟨u,n,r,s,rfl⟩,by omega,fun eq x a => ?_⟩
    rcases List.mem_cons.mp a with rfl|a
    · exact fun t y => ⟨j,p,by have := b t y; omega⟩
    · exact v (by omega) x a

def Uniform (H : Row) (w : Word) (c : Nat) :=
  ∀ v, Support w v → 2 ≤ v.length → Picks H v c

theorem enough (win : Picks H w c)
    (h : ∀ d, Common H w d → Cheaper H w c d) : Uniform H w c := by
  intro v o l
  have a : Common H v c := by
    obtain ⟨_,_,s,_⟩ := win
    exact fun x m => feasible.mpr ⟨_,s⟩ x ((o x).mpr m)
  obtain ⟨n,u,lo⟩ := least (p:=Sum H v c) (feasible.mp a)
  refine ⟨l,n,u,fun d j t => ?_⟩
  have cd := h d (fun x z => feasible.mpr ⟨j,t⟩ x ((o x).mp z))
  obtain ⟨k,s,r,b⟩ := lift (fun x z => cd x ((o x).mpr z)) t
  have := lo k s
  by_cases small : n < j
  · exact Or.inl small
  have dc := b (by omega)
  obtain ⟨_,_,m,f⟩ := win
  obtain ⟨i,q,wk,_⟩ := lift (fun x z => dc x ((o x).mp z)) m
  have := f d i q
  unfold Before at *
  omega

theorem more (s : Sum H w d m) (p : H x d j) (k : Nat) :
    Sum H (List.replicate k x ++ w) d (k*j+m) := by
  induction k with
  | zero => simpa
  | succ k ih =>
    rw [List.replicate_succ,List.cons_append]
    exact ⟨_,_,p,ih,by rw [Nat.succ_mul]; omega⟩

theorem penalty (p : ∀ i, H x c i → j < i) {k}
    (s : Sum H (List.replicate k x ++ w) c m) : k*j+k ≤ m := by
  induction k generalizing m with
  | zero => simp
  | succ k ih =>
    rw [List.replicate_succ,List.cons_append] at s
    obtain ⟨i,n,a,b,e⟩ := s
    have := p i a
    have := ih b
    rw [Nat.succ_mul]
    omega

theorem reverse (t : Sum H w d m) (z : H x d j)
    (bad : ∀ i, H x c i → j < i) :
    ¬ Picks H (List.replicate (m+1) x ++ w) c := by
  rintro ⟨_,n,s,f⟩
  have := penalty bad s
  have := f _ _ (more t z (m+1))
  unfold Before at *
  omega

theorem criterion (len : 2 ≤ w.length) :
    Uniform H w c ↔ Picks H w c ∧ ∀ d, Common H w d → Cheaper H w c d := by
  refine ⟨fun u => ⟨u w (fun _ => Iff.rfl) len,?_⟩,fun h => enough h.1 h.2⟩
  intro d t x a j z
  obtain ⟨m,s⟩ := feasible.mp t
  apply Classical.byContradiction
  intro b
  have bad : ∀ i, H x c i → j < i :=
    fun i e => Nat.lt_of_not_ge (fun r => b ⟨i,e,r⟩)
  apply reverse s z bad
  apply u
  · intro y
    simp [List.mem_replicate]
    grind
  · simp; omega

#print axioms criterion
#print axioms reverse
end Repeated
end Envelope
