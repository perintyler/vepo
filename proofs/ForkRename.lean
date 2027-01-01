import PanelReuse
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

def base (i : Nat) := if i=0 then [] else Panel.fork i
def row (i : Nat) := expose [0,1] (base i)
def Valid (B i : Nat) := i=0 ∨ (2≤i ∧ i<B)

def rename (i j c : Nat) := if c=i then j else c

theorem stepEnd (p : Walk (base i) x c (n+1)) : c=i ∧ i≠0 := by
  cases p with
  | step _ t =>
    by_cases a : i=0 <;> simp [base,Panel.fork,a] at t <;> omega

theorem small (v : Valid B i) (b : 2≤B) : Bound (visible [0,1]) (row i) B := by
  constructor
  · simp [visible];omega
  rintro x c n ⟨a,p⟩
  refine ⟨a,?_⟩
  cases n with
  | zero => cases p;simp at a;omega
  | succ n => have := stepEnd p;unfold Valid at v;omega

theorem old (a : 2≤i) (b : 2≤j) (p : row i x c n) : row j x (rename i j c) n := by
  obtain ⟨v,u⟩ := p
  refine ⟨v,?_⟩
  have t : x=0 ∨ x=1 := by simpa using v
  cases u with
  | start => rw [rename,ite_eq_right (by omega)];exact .start
  | @step y z m q r =>
    simp [base,Panel.fork,show i≠0 by omega] at r
    cases m with
    | zero =>
      cases q
      have : c=i := by omega
      subst c
      rw [rename,ite_eq_left rfl]
      exact .step .start (by simp [base,Panel.fork,show j≠0 by omega];omega)
    | succ m => have := stepEnd q;omega

theorem via (l : Late B E) (a : 2≤i) (u : i<B) (b : 2≤j)
    (p : Path E (row i) x c n) : Path E (row j) x (rename i j c) n := by
  induction p with
  | old t => exact .old (old a b t)
  | self f =>
    have := l _ f
    rw [rename,ite_eq_right (by omega)]
    exact .self f
  | step f m _ ih => exact .step f m ih

theorem transfer (l : Late B E) (a : 2≤i) (u : i<B) (b : 2≤j)
    (p : Sum (Path E (row i)) w c n) : Sum (Path E (row j)) w (rename i j c) n := by
  induction w generalizing n with
  | nil => exact p
  | cons _ _ ih =>
    obtain ⟨_,_,t,y,rfl⟩ := p
    exact ⟨_,_,via l a u b t,ih y,rfl⟩

#print axioms small
#print axioms transfer
end ForkTests
end Envelope
