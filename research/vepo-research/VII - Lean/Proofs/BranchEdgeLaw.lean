import BranchEdgeSole
namespace Envelope
namespace HistoryBranchEdge
open HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

theorem small (h : n=1) (i : Fin n) : Sole answer (zero n) (point i) := by
  refine ⟨[],by simp [LegalList],?_⟩
  intro u v
  have e (x : Pattern n) : x=zero n ∨ x=point i :=
    decideEnd (fun j d => False.elim (d (Fin.ext (by omega))))
  have r := e u
  have q := e v
  simp only [EqualOn,Ends]
  grind

theorem law (d : s≠t) :
    Sole answer s t ↔ Required s t ∧ (Above s t ∨ n=1) := by
  constructor
  · intro p
    have a := must (jointChannel n) d p
    refine ⟨a,?_⟩
    by_cases b : Above s t
    · exact .inl b
    obtain ⟨i,r⟩ := bottom a b
    right
    rcases r with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact narrow p
    exact narrow (symmetric p)
  rintro ⟨a,b⟩
  by_cases z : Above s t
  · exact above (jointChannel n) a z
  have h := b.resolve_left z
  obtain ⟨i,r⟩ := bottom a z
  rcases r with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact small h i
  exact symmetric (small h i)

#print axioms small
#print axioms law
end HistoryBranchEdge
end Envelope
