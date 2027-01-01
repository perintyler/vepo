import RecordTable
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

def prepend (t : Word) : Word → List Nat → List Nat
  | [], vs => vs
  | c::cs, vs => row c t (prepend t cs vs)

theorem extend (t p w : Word) :
    prepend t p (table t w) = table t (p++w) := by
  induction p with
  | nil => rfl
  | cons c cs ih => rw [prepend,ih,List.cons_append,table]

theorem expose (p w t : Word) :
    score (p++w) (p++t)=p.length+score w t := by
  induction p with
  | nil => simp
  | cons c cs ih =>
    obtain ⟨z,⟨a,b⟩,e⟩ := achieve (c::cs++w) (c::cs++t)
    have l := bound _ _ _ ⟨a.tail,b.tail⟩
    change z.tail.length ≤ score (cs++w) (cs++t) at l
    have f := join [c] (cs++w) [c] (cs++t)
    rw [(exact ..).mpr (List.Sublist.refl _)] at f
    simp only [List.length_tail,List.length_cons,List.length_nil,List.cons_append,
      List.nil_append] at l e f ⊢
    omega

theorem sameRows (h : ∀ p r : Word, t=p++r → score u r=score v r) :
    table t u=table t v := by
  rw [runTable,runTable]
  induction t with
  | nil => exact congrArg (fun n => [n]) (h [] [] rfl)
  | cons c cs ih =>
    rw [cells,cells,h [] _ rfl]
    exact congrArg (List.cons _) (ih (fun p r e => h (c::p) r (by simp [e])))

theorem complete :
    table t u=table t v ↔ ∀ p, score (p++u) t=score (p++v) t := by
  constructor
  · intro h p
    rw [← fastLaw,← fastLaw (p++v),fast,fast,← extend,← extend,h]
  intro h
  apply sameRows
  rintro p r rfl
  specialize h p
  rw [expose,expose] at h
  omega

#print axioms complete
end Residual
end Alignment
end CutModel
