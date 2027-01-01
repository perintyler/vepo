import LinearBudget
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

abbrev src (i : Nat) := 1+i
abbrev dst (n j : Nat) := n+1+j
abbrev cutoff (n : Nat) := 2*n+1
abbrev base (n : Nat) := 3*n+1
def vis (n x : Nat) := x<cutoff n
def Source (n x : Nat) := ∃ i<n, x=src i

structure Form (n : Nat) (R E : Graph) : Prop where
  zero : ∀ i<n, E (src i) 0
  edges : ∀ x y, E x y →
    (Source n x ∧ (y=0 ∨ ¬vis n y)) ∨ (¬vis n x ∧ ∃ j<n, y=dst n j)
  pairs : ∀ i<n, ∀ j<n, R i j ↔ ∃ z, E (src i) z ∧ E z (dst n j)

theorem source (v : i<n) : vis n (src i) := by unfold vis cutoff src;omega
theorem target (v : j<n) : vis n (dst n j) := by unfold vis cutoff dst;omega
theorem zero (n) : vis n 0 := by unfold vis cutoff;omega

theorem first (h : Form n R E) (e : E x y) (s : vis n x) :
    Source n x ∧ (y=0 ∨ ¬vis n y) :=
  (h.edges _ _ e).resolve_right fun z => z.1 s

theorem second (h : Form n R E) (e : E x y) (s : ¬vis n x) :
    ∃ j<n, y=dst n j := by
  rcases h.edges _ _ e with ⟨⟨i,p,rfl⟩,_⟩|u
  · exact False.elim (s (source p))
  exact u.2

theorem sink (h : Form n R E) (s : vis n x) (a : ¬Source n x) (p : Route E x y k) :
    y=x ∧ k=0 := by
  cases p with
  | self => exact ⟨rfl,rfl⟩
  | step e _ => exact False.elim (a (first h e s).1)

theorem noSource (_l : j<n) : ¬Source n (dst n j) := by
  unfold Source dst src
  rintro ⟨_,_,e⟩
  omega

theorem noZero (n : Nat) : ¬Source n 0 := by simp [Source,src];omega

theorem acyclic (h : Form n R E) : DAG E := by
  classical
  let r (x : Nat) := if cutoff n≤x then 1 else if 1≤x ∧ x≤n then 2 else 0
  have down (x y) (e : E x y) : r y<r x := by
    rcases h.edges _ _ e with ⟨⟨i,p,rfl⟩,rfl|q⟩|⟨q,j,p,rfl⟩
    all_goals unfold r; simp only [vis,cutoff,src,dst] at * <;> grind
  have dec {x y k} (s : Route E x y k) : r y+k≤r x := by
    induction s with
    | self => simp
    | step e _ ih => have := down _ _ e;omega
  exact fun _ _ s => by have := dec s;omega

#print axioms acyclic
end Incidence
end Rewire
end Envelope
