import ForkRename
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

theorem visibleWin (l : Late B E) (a : 2≤i) (u : i<B) (b : 2≤j) (v : j<B)
    (s : c<2) (p : Picks (Path E (row i)) w c) : Picks (Path E (row j)) w c := by
  obtain ⟨t,n,h,f⟩ := p
  have e := transfer l a u b h
  rw [rename,ite_eq_right (by omega)] at e
  refine ⟨t,n,e,?_⟩
  intro y m g
  have d := f _ _ (transfer l b v a g)
  unfold Before rename at *
  split at d <;> omega

theorem support (l : Late B E) (s : 2≤c) (t : c<B)
    (p : Path E (row i) x c n) : c=i := by
  induction p with
  | old r =>
    obtain ⟨v,q⟩ := r
    cases q with
    | start => simp at v;omega
    | step u e =>
      exact (stepEnd (.step u e)).1
  | self f => have := l _ f;omega
  | step _ _ _ ih => exact ih s t

structure Query (B : Nat) where
  ext : Extension
  late : Late B ext
  word : Word
  target : Nat
  small : target<B

def exception (q : Query B) := if q.target<2 then 0 else q.target
def observed (q : Query B) (i : Nat) := Picks (Path q.ext (row i)) q.word q.target

theorem singleton (q : Query B) (a : Valid B i) (b : Valid B j)
    (u : i≠exception q) (v : j≠exception q) : observed q i ↔ observed q j := by
  unfold exception at u v
  unfold Valid at a b
  by_cases t : q.target<2
  · rw [ite_eq_left t] at u v
    exact ⟨visibleWin q.late (by omega) (by omega) (by omega) (by omega) t,
      visibleWin q.late (by omega) (by omega) (by omega) (by omega) t⟩
  have bad : ∀ k, k≠q.target → ¬observed q k := by
    rintro k h ⟨l,_,d,_⟩
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil q.word (by intro e;rw [e] at l;simp at l)
    obtain ⟨_,z⟩ := Copies.common d x m
    exact h (support q.late (by omega) q.small z).symm
  rw [ite_eq_right t] at u v
  exact iff_of_false (bad _ u) (bad _ v)

#print axioms singleton
end ForkTests
end Envelope
