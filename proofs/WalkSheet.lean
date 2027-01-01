import WalkExact
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

abbrev Sheet := List (Nat × Nat)
def labels (ds : Sheet) : Labels := fun z => ds.lookup z

def Lists (es : Edges) (x : Nat) (ds : Sheet) :=
  ∀ y n, (y,n)∈ds ↔ Walk es x y n ∧ ∀ k, Walk es x y k → n≤k

def Coherent (ds : Sheet) := ∀ y n, (y,n)∈ds → labels ds y=some n

variable {ds : Sheet}

theorem member (v : labels ds y=some n) : (y,n)∈ds := by
  obtain ⟨l,r,e,_⟩ := List.lookup_eq_some_iff.mp v
  simp [e]

theorem consistent (v : Lists es x ds) : Coherent ds := by
  intro y n m
  cases e : labels ds y with
  | none =>
    have := List.lookup_eq_none_iff.mp e (y,n) m
    simp at this
  | some k =>
    obtain ⟨p,u⟩ := (v _ _).mp (member e)
    obtain ⟨q,t⟩ := (v _ _).mp m
    exact congrArg some (Nat.le_antisymm (u _ q) (t _ p))

theorem spec : Lists es x ds ↔ Coherent ds ∧ Local es x (labels ds) := by
  rw [iffLocal]
  constructor
  · intro v
    have c := consistent v
    exact ⟨c,fun y n => (Iff.intro member (c y n)).trans (v y n)⟩
  rintro ⟨c,a⟩ y n
  exact (Iff.intro (c y n) member).trans (a y n)

#print axioms spec
end AuditWalk
end Envelope
