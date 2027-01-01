import WalkDecide
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

abbrev Bundle := List (Nat × Sheet)

def unambiguous (b : Bundle) : Bool :=
  b.all fun r => readBook b r.1 == r.2

def submit (es : Edges) (w : Word) (b : Bundle) : Option Report :=
  if unambiguous b then run es w (readBook b) else none

def Consistent (b : Bundle) := ∀ x d, (x,d)∈b → readBook b x=d

variable {b : Bundle}

theorem unambiguousLaw : unambiguous b=true ↔ Consistent b := by
  simp only [unambiguous,List.all_eq_true,beq_iff_eq,Consistent]
  exact ⟨fun h x d m => h (x,d) m,fun h p m => h _ _ m⟩

theorem submitLaw {v : Word} {s t : Outcome} :
    submit es w b=some (v,s,t) ↔ Consistent b ∧ Checked es w (readBook b) ∧
      v=maxima (Walk es) w ∧ Answers es w s ∧ Answers es v t := by
  simp [submit,unambiguousLaw,runLaw]

theorem bad : submit es w b=none ↔ ¬(Consistent b ∧ Checked es w (readBook b)) := by
  unfold submit
  split <;> simp_all [unambiguousLaw,reject]

theorem present (a : Checked es w (readBook b)) (m : x∈w) :
    ∃ d, (x,d)∈b ∧ Lists es x d := by
  have v := a x m
  cases t : b.lookup x with
  | some d =>
    obtain ⟨u,z,e,_⟩ := List.lookup_eq_some_iff.mp t
    exact ⟨d,by simp [e],by simpa [readBook,t] using v⟩
  | none =>
    have := (v x 0).mpr ⟨.start,fun _ _ => Nat.zero_le _⟩
    simp [readBook,t] at this

#print axioms submitLaw
#print axioms bad
end AuditWalk
end Envelope
