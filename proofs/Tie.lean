import Columns
namespace Envelope.Tie

def face (x : Nat) := x=3 ∨ x=4

/-- Two extreme profiles and a sliding interior one. IDs 3 and 4 are
    incomparable inputs. Only the shared part of their ancestry matters. -/
def table (b : Bool) : Row := fun x c n => face x ∧
  ((c=x ∧ n=0) ∨ (c=0 ∧ n=if x=3 then (if b then 2 else 3) else (if b then 4 else 3)) ∨
   (c=1 ∧ n=if x=3 then 1 else 5) ∨ (c=2 ∧ n=if x=3 then 5 else 1))

theorem bound (b) : Bound face (table b) 5 := by
  constructor
  · unfold face; intros; omega
  · intro x c n h
    refine ⟨h.1,?_⟩
    unfold table face at h
    omega

theorem unit (b) : UnitRows face (table b) := by
  constructor
  · exact fun _ h => ⟨h,Or.inl ⟨rfl,rfl⟩⟩
  · intro y d h
    unfold table at h
    cases b <;> by_cases t : y=3 <;> simp [t] at h <;> omega

def line (u v : Nat) (w : Word) := w.count 3 * u + w.count 4 * v

theorem linear {H : Row} {c u v n : Nat} {w : Word}
    (col : ∀ x k, face x → (H x c k ↔ k = if x=3 then u else v))
    (o : Over face w) : Sum H w c n ↔ n=line u v w := by
  induction w generalizing n with
  | nil => simp [Sum,line]
  | cons x xs ih =>
    have h := o x (by simp)
    have t : Over face xs := fun i m => o i (by simp [m])
    simp only [Sum, col _ _ h, ih t]
    rcases h with rfl|rfl <;> simp [line,Nat.add_mul] <;> omega

theorem sliding {b : Bool} {w : Word} {n} (o : Over face w) :
    Sum (table b) w 0 n ↔ n=line (if b then 2 else 3) (if b then 4 else 3) w := by
  apply linear _ o
  rintro x k (rfl|rfl) <;> simp [table,face]

theorem leftLine {b : Bool} {w : Word} {n} (o : Over face w) :
    Sum (table b) w 1 n ↔ n=line 1 5 w := by
  apply linear _ o
  rintro x k (rfl|rfl) <;> simp [table,face]

theorem rightLine {b : Bool} {w : Word} {n} (o : Over face w) :
    Sum (table b) w 2 n ↔ n=line 5 1 w := by
  apply linear _ o
  rintro x k (rfl|rfl) <;> simp [table,face]

theorem same {b b' : Bool} {w : Word} {c n} (ne : c ≠ 0)
    (s : Sum (table b) w c n) : Sum (table b') w c n := by
  induction w generalizing n with
  | nil => exact s
  | cons x xs ih =>
    obtain ⟨i,j,h,q,t⟩ := s
    exact ⟨i,j,by simpa [table,ne] using h,ih q,t⟩

theorem dominates {b b' : Bool} {w : Word} (o : Over face w) :
    Improves (table b) (table b') w := by
  intro c n s
  by_cases e : c = 0
  · subst c
    have h := (sliding o).mp s
    by_cases l : w.count 4 < w.count 3
    · exact ⟨1,_,(leftLine o).mpr rfl,by unfold Before line at *; cases b <;> simp at h <;> omega⟩
    by_cases r : w.count 3 < w.count 4
    · exact ⟨2,_,(rightLine o).mpr rfl,by unfold Before line at *; cases b <;> simp at h <;> omega⟩
    exact ⟨0,_,(sliding o).mpr rfl,by
      unfold Before line at *
      cases b <;> cases b' <;> simp_all <;> omega⟩
  · exact ⟨c,n,same e s,Or.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem identical : Substitutable face (table false) (table true) := by
  apply (full (bound _) (bound _) (unit _) (unit _)).mpr
  intro w o _ _ _
  exact ⟨transfer (dominates o) (dominates o),transfer (dominates o) (dominates o)⟩

theorem tieWins (b : Bool) : Best (table b) [3,4] 0 6 := by
  constructor
  · apply (sliding (by simp [Over,face])).mpr
    cases b <;> decide
  · intro d k s
    simp [Sum,table,face] at s
    unfold Before
    cases b <;> simp at s <;> omega

theorem movingWinner :
    Needed face (table false) 0 ∧ Needed face (table true) 0 ∧
    table false 3 0 3 ∧ ¬ table true 3 0 3 := by
  exact ⟨⟨[3,4],by simp [Over,face],by decide,6,tieWins _⟩,
    ⟨[3,4],by simp [Over,face],by decide,6,tieWins _⟩,
    by simp [table,face],by simp [table,face]⟩

#print axioms identical
#print axioms movingWinner
end Envelope.Tie
