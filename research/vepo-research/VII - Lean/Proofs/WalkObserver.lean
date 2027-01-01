import WalkChoice
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

variable {f : Book}
def reduced (f : Book) (w : Word) :=
  w.eraseDups.filter fun y => w.all fun x => x==y || (labels (f x) y).isNone

theorem reducedLaw (a : Checked es w f) : reduced f w=maxima (Walk es) w := by
  unfold reduced maxima
  apply List.filter_congr
  intro y _
  apply Bool.eq_iff_iff.mpr
  simp only [List.all_eq_true,Bool.or_eq_true,beq_iff_eq,Option.isNone_iff_eq_none,
    decide_eq_true_eq]
  constructor
  · intro t x m ne
    exact (absent (sound (spec.mp (a x m)).2)).mp ((t x m).resolve_left ne)
  intro t x m
  by_cases e : x=y
  · exact .inl e
  exact .inr ((absent (sound (spec.mp (a x m)).2)).mpr (t x m e))

theorem subset (a : Checked es w f) : Checked es (reduced f w) f :=
  fun x m => a x (List.mem_eraseDups.mp (List.mem_filter.mp m).1)

abbrev Outcome := Option (Nat × Nat)
abbrev Report := Word × Outcome × Outcome

def run (es : Edges) (w : Word) (f : Book) : Option Report :=
  if audit es w f then
    let v := reduced f w
    some (v,choose f w,choose f v)
  else none

def Answers (es : Edges) (w : Word) (o : Outcome) :=
  ∀ c n, o=some (c,n) ↔ 2≤w.length ∧ Best (Walk es) w c n

theorem uniqueOutcome {u v : Outcome} (a : Answers es w u) (b : Answers es w v) : u=v := by
  cases u with
  | some p =>
    obtain ⟨c,n⟩ := p
    exact ((b c n).mpr ((a c n).mp rfl)).symm
  | none =>
    cases v with
    | some p =>
      obtain ⟨c,n⟩ := p
      exact (a _ _).mpr ((b c n).mp rfl)
    | none => rfl

theorem runLaw {v : Word} {s t : Outcome} :
    run es w f=some (v,s,t) ↔ Checked es w f ∧ v=maxima (Walk es) w ∧
      Answers es w s ∧ Answers es v t := by
  unfold run
  split
  · rename_i u
    have a := auditLaw.mp u
    have p : Answers es w (choose f w) := fun _ _ => chooseLaw a
    have q : Answers es (reduced f w) (choose f (reduced f w)) :=
      fun _ _ => chooseLaw (subset a)
    constructor
    · intro e
      cases e
      exact ⟨a,reducedLaw a,p,q⟩
    rintro ⟨_,e,b,c⟩
    rw [← reducedLaw a] at e
    subst v
    dsimp only
    rw [uniqueOutcome p b,uniqueOutcome q c]
  rename_i u
  simp [show ¬Checked es w f from fun a => u (auditLaw.mpr a)]

theorem reject : run es w f=none ↔ ¬Checked es w f := by simp [run,auditLaw]

#print axioms runLaw
#print axioms reject
end AuditWalk
end Envelope
