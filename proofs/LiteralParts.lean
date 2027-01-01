import LiteralReach
namespace Envelope
namespace LiteralTest
open Duel Leaves Prune
variable {I : Nat → Prop} {H G : Row} {B : Nat}

def Raw (I : Nat → Prop) (H G : Row) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over (Vis I E) w → (∃ x∈w, I x) →
      ∀ c, Picks (Literal I E H) w c ↔ Picks (Literal I E G) w c

theorem parts (h : Bound I H B) (g : Bound I G B) :
    Equivalent I H G ↔ Off I H G ∧ Pure I (closed I H) (closed I G) ∧ Raw I H G := by
  rw [← allFresh h g]
  constructor
  · intro s
    exact ⟨recoverOff h g s,fun E l a b w f =>
      (s E l a b w (fun _ m => Or.inr (f _ m))).2.1,
      fun E l a b w z _ => (s E l a b w z).2.1⟩
  rintro ⟨p,q,r⟩ E l a b w o
  have k (v : Word) (t : Over (Vis I E) v) :
      ∀ c, Picks (Literal I E H) v c ↔ Picks (Literal I E G) v c := by
    by_cases s : ∃ x∈v, I x
    · exact r E l a b v t s
    exact q E l a b v (fun x m => Or.resolve_left (t x m) (fun i => s ⟨x,m,i⟩))
  have m := stable a b p o
  refine ⟨m,k w o,?_⟩
  rw [m]
  exact k _ (fun x f => o x (List.mem_eraseDups.mp (List.mem_filter.mp f).1))

#print axioms parts
end LiteralTest
end Envelope
