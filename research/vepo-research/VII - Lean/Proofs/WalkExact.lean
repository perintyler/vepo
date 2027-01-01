import WalkLocal
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

theorem covers (v : Accurate es x D) (p : Walk es x y k) :
    ∃ n, D y=some n ∧ n≤k := by
  obtain ⟨n,t,u⟩ := least (show ∃ n, Walk es x y n from ⟨k,p⟩)
  exact ⟨n,(v y n).mpr ⟨t,u⟩,u k p⟩

theorem complete (v : Accurate es x D) : Local es x D := by
  refine ⟨(v x 0).mpr ⟨.start,fun _ _ => Nat.zero_le _⟩,?_,?_⟩
  · intro y z e n t
    exact covers v (.step ((v _ _).mp t).1 e)
  intro z n h ne
  cases ((v _ _).mp h).1 with
  | start => contradiction
  | step p e =>
    obtain ⟨m,a,b⟩ := covers v p
    exact ⟨_,m,e,a,by omega⟩

theorem iffLocal : Local es x D ↔ Accurate es x D := ⟨sound,complete⟩

theorem absent (v : Accurate es x D) : D y=none ↔ ¬ ∃ k, Walk es x y k := by
  constructor
  · rintro t ⟨k,p⟩
    obtain ⟨_,a,_⟩ := covers v p
    simp [t] at a
  intro e
  cases t : D y with
  | none => rfl
  | some n => exact False.elim (e ⟨n,((v y n).mp t).1⟩)

#print axioms iffLocal
end AuditWalk
end Envelope
