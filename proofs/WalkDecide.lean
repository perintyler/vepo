import WalkHistory
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

open Duel
variable {ids : Word} {f g : Book} {gs : Edges}

def decideHistory (ids : Word) (es gs : Edges) (f g : Book) : Option (Option Counter) :=
  if audit es ids f && audit gs ids g then
    some (diagnose (table f) (table g) ids (targets ids f) (targets ids g))
  else none

def cut (ids : Word) (f g : Book) := Data.cutoff ids (targets ids f) (targets ids g)

theorem refusal : decideHistory ids es gs f g=none ↔
    ¬(Checked es ids f ∧ Checked gs ids g) := by
  simp [decideHistory,auditLaw]

theorem same : decideHistory ids es gs f g=some none ↔
    Checked es ids f ∧ Checked gs ids g ∧
      Substitutable (visible ids) (expose ids es) (expose ids gs) := by
  unfold decideHistory
  split
  · rename_i e
    obtain ⟨l,r⟩ := Bool.and_eq_true_iff.mp e
    have a := auditLaw.mp l
    have b := auditLaw.mp r
    rw [Option.some.injEq,diagnoseLaw (valid a) (valid b) (listedGraph a) (listedGraph b)
      (bounded a (.inl rfl)) (bounded b (.inr rfl))]
    simp [a,b]
  rename_i e
  simp only [Bool.and_eq_true,auditLaw] at e
  simp [and_assoc.symm,e]

theorem witness {c : Counter} (e : decideHistory ids es gs f g=some (some c)) :
    Checked es ids f ∧ Checked gs ids g ∧
    Correct (visible ids) (cut ids f g) (expose ids es) (expose ids gs) c := by
  unfold decideHistory at e
  split at e
  · rename_i v
    obtain ⟨l,r⟩ := Bool.and_eq_true_iff.mp v
    have a := auditLaw.mp l
    have b := auditLaw.mp r
    exact ⟨a,b,certified (valid a) (valid b) (listedGraph a) (listedGraph b)
      (bounded a (.inl rfl)) (bounded b (.inr rfl)) (Option.some.inj e)⟩
  contradiction

theorem stable (p t : Ballot.Policy (visible ids) (cut ids f g)) (T : Nat)
    (a : Checked es ids f) (b : Checked gs ids g) :
    decideHistory ids es gs f g=some none ↔
      ∀ q : Ballot.Stable (visible ids) (cut ids f g), Ballot.Later T q →
        (Ballot.sees p (expose ids es) q.val ↔ Ballot.sees t (expose ids gs) q.val) := by
  have h : Bound (visible ids) (expose ids es) (cut ids f g) := bounded a (.inl rfl)
  have j : Bound (visible ids) (expose ids gs) (cut ids f g) := bounded b (.inr rfl)
  rw [same,full h j unit unit,Ballot.stableLaw h j]
  simp [a,b]

#print axioms same
#print axioms witness
#print axioms stable
end AuditWalk
end Envelope
