import Std

/- Relations enumerate attainable lengths. No decidability, shortest-path oracle
   or triangle inequality is assumed. IDs are ranks in the common lexical order. -/
namespace Envelope
abbrev Row := Nat → Nat → Nat → Prop
abbrev Word := List Nat
abbrev Over (I : Nat → Prop) (w : Word) := ∀ x ∈ w, I x
variable {H G : Row} {w : Word} {c n : Nat}

def Sum (H : Row) : Word → Nat → Nat → Prop
  | [], _, n => n = 0
  | x :: xs, c, n => ∃ a b, H x c a ∧ Sum H xs c b ∧ n = a + b

def Before (n c m d : Nat) := n < m ∨ (n = m ∧ c ≤ d)

def Best (H : Row) (w : Word) (c n : Nat) :=
  Sum H w c n ∧ ∀ d m, Sum H w d m → Before n c m d

def Picks (H : Row) (w : Word) (c : Nat) :=
  2 ≤ w.length ∧ ∃ n, Best H w c n

def Exact (H G : Row) (w : Word) :=
  ∀ c n, Best H w c n ↔ Best G w c n

def Pure (I : Nat → Prop) (H G : Row) :=
  ∀ w, Over I w → 2 ≤ w.length → Exact H G w

theorem least {p : Nat → Prop} (h : ∃ i, p i) :
    ∃ i, p i ∧ ∀ j, p j → i ≤ j := by
  obtain ⟨i, hi⟩ := h
  induction i using Nat.strongRecOn with
  | ind i ih =>
    by_cases e : ∃ j, j < i ∧ p j
    · obtain ⟨j, lt, hj⟩ := e
      exact ih j lt hj
    · exact ⟨i, hi, fun j hj => Nat.le_of_not_gt (fun h => e ⟨j,h,hj⟩)⟩

theorem attain (h : Sum H w c n) : ∃ d m, Best H w d m := by
  obtain ⟨m, hm, lo⟩ := least (p := fun k => ∃ i, Sum H w i k) ⟨n,c,h⟩
  obtain ⟨d, hd, lex⟩ := least hm
  refine ⟨d,m,hd,fun i k hk => ?_⟩
  rcases Nat.eq_or_lt_of_le (lo k ⟨i,hk⟩) with eq|lt
  · subst k; exact Or.inr ⟨rfl,lex i hk⟩
  · exact Or.inl lt

def Improves (H G : Row) (w : Word) :=
  ∀ c n, Sum H w c n → ∃ d m, Sum G w d m ∧ Before m d n c

theorem transfer (hg : Improves H G w) (gh : Improves G H w)
    (win : Best H w c n) : Best G w c n := by
  have low : ∀ i k, Sum G w i k → Before n c k i := by
    intro i k h
    obtain ⟨j,l,s,a⟩ := gh i k h
    have b := win.2 j l s
    unfold Before at *
    omega
  obtain ⟨i,k,s,a⟩ := hg c n win.1
  have b := low i k s
  unfold Before at a b
  have : k = n := by omega
  have : i = c := by omega
  subst k; subst i
  exact ⟨s,low⟩

structure Extension where
  fresh : Nat → Prop
  parents : Nat → List Nat

/-- Finite fresh ID set with a strict topological numbering.
    Collision exclusions are stated separately for each old history. -/
def Legal (I : Nat → Prop) (E : Extension) :=
  (∃ bound, ∀ x, E.fresh x → x < bound) ∧
  (∃ rank : Nat → Nat, ∀ x, E.fresh x → ∀ y ∈ E.parents x,
    I y ∨ (E.fresh y ∧ rank y < rank x))

def Separate (I : Nat → Prop) (H : Row) (E : Extension) :=
  (∀ x, I x → ¬ E.fresh x) ∧ (∀ x c n, H x c n → I x ∧ ¬ E.fresh c)

inductive Path (E : Extension) (H : Row) : Row
  | old {x c n} : H x c n → Path E H x c n
  | self {x} : E.fresh x → Path E H x x 0
  | step {x y c n} : E.fresh x → y ∈ E.parents x → Path E H y c n →
      Path E H x c (n+1)

variable {I : Nat → Prop} {E : Extension}

inductive Entry (I : Nat → Prop) (E : Extension) : Row
  | stop {x} : I x → Entry I E x x 0
  | step {x y c n} : E.fresh x → y ∈ E.parents x → Entry I E y c n →
      Entry I E x c (n+1)

theorem splitPath (sep : Separate I H E) (old : ¬ E.fresh c)
    {x} (p : Path E H x c n) :
    ∃ i a b, I i ∧ Entry I E x i a ∧ H i c b ∧ n = a+b := by
  induction p with
  | old h =>
    have hi := (sep.2 _ _ _ h).1
    exact ⟨_,0,_,hi,.stop hi,h,(Nat.zero_add _).symm⟩
  | self f => exact False.elim (old f)
  | step f e _ ih =>
    obtain ⟨i,a,b,h,r,s,t⟩ := ih old
    exact ⟨i,a+1,b,h,.step f e r,s,by omega⟩

theorem glue {x i a b} (p : Entry I E x i a) (h : H i c b) :
    Path E H x c (a+b) := by
  induction p with
  | stop _ => rw [Nat.zero_add]; exact .old h
  | step f e _ ih =>
    rw [Nat.add_right_comm]
    exact .step f e (ih h)

def Lift (E : Extension) (w v : Word) (a : Nat) :=
  ∀ (G : Row) d m, Sum G v d m → Sum (Path E G) w d (a+m)

theorem splitSum (sep : Separate I H E) (old : ¬ E.fresh c)
    (s : Sum (Path E H) w c n) :
    ∃ v a b, Over I v ∧ v.length = w.length ∧ Lift E w v a ∧ Sum H v c b ∧ n = a+b := by
  induction w generalizing n with
  | nil =>
    exact ⟨[],0,0,by simp [Over],rfl,by simp [Lift,Sum],rfl,s⟩
  | cons x xs ih =>
    obtain ⟨u,t,p,q,r⟩ := s
    obtain ⟨i,j,k,hi,l,h,eq⟩ := splitPath sep old p
    obtain ⟨v,a,b,o,len,lift,sum,eq'⟩ := ih q
    refine ⟨i::v,j+a,k+b,by simp [Over,hi]; exact o,by simp [len],?_,⟨k,b,h,sum,rfl⟩,by omega⟩
    intro G d m sm
    obtain ⟨u',v',h',t',eq''⟩ := sm
    exact ⟨_,_,glue l h',lift G d v' t',by omega⟩

theorem freshSum (sep : Separate I H E) (f : E.fresh c)
    (s : Sum (Path E H) w c n) : Sum (Path E G) w c n := by
  induction w generalizing n with
  | nil => exact s
  | cons x xs ih =>
    obtain ⟨u,t,p,q,r⟩ := s
    refine ⟨u,t,?_,ih q,r⟩
    clear ih q r
    induction p with
    | old h => exact False.elim ((sep.2 _ _ _ h).2 f)
    | self h => exact .self h
    | step h m _ next => exact .step h m (next f)

theorem improve (sep : Separate I H E) (eq : Pure I H G) (len : 2 ≤ w.length) :
    Improves (Path E H) (Path E G) w := by
  intro i k s
  by_cases f : E.fresh i
  · exact ⟨i,k,freshSum sep f s,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
  obtain ⟨v,a,b,o,l,lift,h,r⟩ := splitSum sep f s
  obtain ⟨d,m,t⟩ := attain h
  have le := t.2 i b h
  exact ⟨d,_,lift G d m ((eq v o (by omega) d m).mp t).1,by unfold Before at *; omega⟩

theorem extend (sh : Separate I H E) (sg : Separate I G E) (eq : Pure I H G)
    (len : 2 ≤ w.length) : Exact (Path E H) (Path E G) w := by
  have a := improve sh eq len
  have b := improve sg (G := H) (fun v o l i k => (eq v o l i k).symm) len
  exact fun _ _ => ⟨transfer a b, transfer b a⟩

theorem exposed (sep : Separate I H E) (old : ¬ E.fresh c)
    (win : Picks (Path E H) w c) :
    ∃ v, Over I v ∧ v.length = w.length ∧ Picks H v c := by
  obtain ⟨len,n,s,lo⟩ := win
  obtain ⟨v,a,b,o,l,lift,h,r⟩ := splitSum sep old s
  refine ⟨v,o,l,by omega,b,h,fun d m sm => ?_⟩
  have := lo d _ (lift H d m sm)
  unfold Before at *
  omega

#print axioms extend
#print axioms exposed
end Envelope
