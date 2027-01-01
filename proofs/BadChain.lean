import EarliestSlot
namespace Obstructions
open Resident
variable {Q : Type} {D : Q → Q → Prop} {A : Q → Nat → Prop} {k : Nat}

def Below (D : Q → Q → Prop) (k : Nat) (x : Nat → Q) (q : Q) :=
  Chain D k x ∧ ∀ i, i < k → D (x i) q

def put (x : Nat → Q) (k : Nat) (p : Q) (j : Nat) := if j < k then x j else p

theorem append (o : Order D) {p q : Q} {x : Nat → Q} (b : Below D k x p) (d : D p q) :
    Below D (k+1) (put x k p) q := by
  constructor
  · intro i j l h
    unfold put
    split <;> split
    · exact b.1 i j l (by omega)
    · exact b.2 i (by omega)
    · omega
    · exact o.1 _
  · intro i _
    unfold put
    split
    · exact o.2 _ _ _ (b.2 i (by omega)) d
    · exact d

theorem witness (o : Order D) {q : Q} :
    Waits D A k q ↔ ∃ x, Below D k x q ∧ ∀ i, i < k → ¬ A (x i) i := by
  induction k generalizing q with
  | zero =>
    exact ⟨fun _ => ⟨fun _ => q,⟨fun _ _ _ l => by omega,fun _ l => by omega⟩,
      fun _ l => by omega⟩,fun _ => by trivial⟩
  | succ k ih =>
    constructor
    · rintro ⟨p,d,w,a⟩
      obtain ⟨x,b,no⟩ := ih.mp w
      refine ⟨put x k p,append o b d,?_⟩
      intro i h
      by_cases l : i < k
      · simpa [put,l] using no i l
      · have : i = k := by omega
        subst i
        simpa [put] using a
    · rintro ⟨x,⟨c,b⟩,no⟩
      exact ⟨x k,b k (by omega),ih.mpr ⟨x,⟨fun i j l g => c i j l (by omega),
        fun i l => c i k (by omega) (by omega)⟩,fun i l => no i (by omega)⟩,no k (by omega)⟩

theorem dual (o : Order D) :
    (¬ ∃ t, Plan D A k t) ↔ ∃ x, Refutes D A k x := by
  rw [feasible o]
  constructor
  · intro h
    obtain ⟨q,w⟩ := Classical.not_forall.mp h
    obtain ⟨x,b,a⟩ := (witness o).mp (Classical.byContradiction w)
    exact ⟨x,b.1,a⟩
  · rintro ⟨x,c,a⟩ h
    apply h (x (k-1))
    exact (witness o).mpr ⟨x,⟨c,fun i l => c i _ (by omega) (by omega)⟩,a⟩

#print axioms witness
#print axioms dual
end Obstructions
