import CutCriterion
namespace CutModel

abbrev Signs := Nat → Nat → Bool → Prop

inductive Walk (E : Signs) : Nat → Nat → Bool → Prop
  | stay (i : Nat) : Walk E i i false
  | step {i j b} : E i j b → Walk E i j b
  | back {i j b} : Walk E i j b → Walk E j i b
  | link {i j k b c} : Walk E i j b → Walk E j k c → Walk E i k (b ^^ c)

def Balanced (E : Signs) := ∀ i, ¬ Walk E i i true
def Colors (E : Signs) (s : Bits) := ∀ i j b, E i j b → (s i ^^ s j)=b

variable {E : Signs} {i j k : Nat} {b c : Bool}

theorem pathColor {s : Bits} (a : Colors E s) (p : Walk E i j b) :
    (s i ^^ s j)=b := by
  induction p with
  | stay => simp
  | step t => exact a _ _ _ t
  | back _ ih => rw [Bool.xor_comm,ih]
  | link _ _ h g => rw [← h,← g,Bool.xor_assoc];simp

theorem uniqueParity (a : Balanced E) (p : Walk E i j b) (q : Walk E i j c) : b=c := by
  have h := p.link q.back
  cases b <;> cases c <;> first | rfl | exact False.elim (a _ h)

def Component (E : Signs) (i k : Nat) := ∃ b, Walk E k i b

theorem sameComponent (p : Walk E i j b) : Component E i=Component E j := by
  funext k
  apply propext
  constructor <;> rintro ⟨c,q⟩
  · exact ⟨_,q.link p⟩
  exact ⟨_,q.link p.back⟩

theorem inhabited (E : Signs) (i : Nat) : ∃ k, Component E i k :=
  ⟨i,false,.stay _⟩

noncomputable def root (E : Signs) (i : Nat) := Classical.choose (inhabited E i)
theorem reaches (E : Signs) (i : Nat) : ∃ b, Walk E (root E i) i b :=
  Classical.choose_spec (inhabited E i)

noncomputable def shade (E : Signs) (i : Nat) := Classical.choose (reaches E i)

theorem coloring (a : Balanced E) : Colors E (shade E) := by
  intro i j b t
  have p := Walk.step t
  have h : root E i=root E j := by
    have e := sameComponent p
    unfold root
    congr 1
  have u : Walk E (root E i) i (shade E i) := Classical.choose_spec (reaches E i)
  have v : Walk E (root E j) j (shade E j) := Classical.choose_spec (reaches E j)
  rw [h] at u
  exact uniqueParity a (u.back.link v) p

theorem balance (E : Signs) : (∃ s, Colors E s) ↔ Balanced E := by
  constructor
  · rintro ⟨s,a⟩ i p
    have := pathColor a p
    simp at this
  exact fun a => ⟨_,coloring a⟩

#print axioms balance
end CutModel
