import SingletonTraceCases
namespace Cache
namespace PastView
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

def Supplied (q : List (Event X E)) (f : X → K) (k : K) :=
  ∃ a∈q, (encode f a).1=.ok k

def Common (L : List (Event X E) → Prop) (g : Label X E O) (f : X → K) (s : O) (k : K) :=
  Seen L g s ∧ ∀ q t, L (q++t) → g q t=s → Supplied q f k

theorem witnessed (p : Forced (Edges L g f) s k) : Seen L g s := by
  cases p with
  | hit m | back m =>
    obtain ⟨q,x,t,u,rfl,_,_⟩ := m
    exact ⟨q,x::t,u,rfl⟩

theorem prefixKey (a : Cold (Edges L g f) (Init L g)) (q t : List (Event X E))
    (m : L (q++t)) (p : Forced (Edges L g f) (g q t) k) : Supplied q f k := by
  rw [← List.reverse_reverse q] at m p ⊢
  generalize q.reverse=v at m p ⊢
  induction v generalizing t with
  | nil =>
    exact False.elim (a _ ⟨_,m,rfl⟩ k p)
  | cons x v ih =>
    rw [List.reverse_cons] at m p ⊢
    let q := v.reverse
    have u : L (q++x::t) := by simpa using m
    by_cases h : (encode f x).1=.ok k
    · exact ⟨x,by simp,h⟩
    have e : Edges L g f (g q (x::t)) (encode f x) (g (q++[x]) t) :=
      ⟨q,x,t,u,rfl,rfl,rfl⟩
    obtain ⟨v,r,z⟩ := ih _ u (.back e h p)
    exact ⟨v,List.mem_append.mpr (.inl r),z⟩

theorem common (a : Cold (Edges L g f) (Init L g)) (p : Forced (Edges L g f) s k) :
    Common L g f s k := by
  refine ⟨witnessed p,?_⟩
  rintro q t m rfl
  exact prefixKey a q t m p

#print axioms witnessed
#print axioms prefixKey
#print axioms common
end PastView
end Cache
