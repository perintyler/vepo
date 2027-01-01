import SlotLoss
import Trace
namespace Obstructions
open Resident

variable {Q I V C O : Type} {D : Q → Q → Prop} {k : Nat}
  {B : Nat → Bag I} {A : Q → Nat → Prop}

def canUse (ok : Q → Bag I → Prop) (B : Nat → Bag I) (q : Q) (i : Nat) :=
  ∃ s, ok q s ∧ ∀ r, s r → B i r

theorem assignment {ok : Q → Bag I → Prop} :
    Works D ok k B ↔ ∃ t, Plan D (canUse ok B) k t := by
  constructor
  · rintro ⟨s,m,t,b,o,h⟩
    exact ⟨t,o,fun q => ⟨b q,s q,m q,h q⟩⟩
  · rintro ⟨t,o,h⟩
    let s q := Classical.choose (h q).2
    exact ⟨s,fun q => (Classical.choose_spec (h q).2).1,t,fun q => (h q).1,o,
      fun q => (Classical.choose_spec (h q).2).2⟩

variable {legal : Trace.Input I V → Prop} {z : Trace.Input I V}
  {m : Q → Trace.Observer I V C O}

def verifies (legal : Trace.Input I V → Prop) (z : Trace.Input I V)
    (m : Q → Trace.Observer I V C O) (q : Q) := Trace.Cert legal z (m q)

theorem allRows (q : Q) (i : Nat) :
    canUse (verifies legal z m) B q i ↔ Trace.Cert legal z (m q) (B i) := by
  constructor
  · rintro ⟨s,h,sub⟩ y l r
    exact h y l (fun a b => r a (sub a b))
  · exact fun h => ⟨_,h,fun _ a => a⟩

theorem countermodels (o : Order D) :
    (¬ Works D (verifies legal z m) k B) ↔
      ∃ x, Chain D k x ∧ ∀ i, i < k → ∃ y, legal y ∧
        (∀ r, B i r → z r = y r) ∧ Trace.log z (m (x i)) ≠ Trace.log y (m (x i)) := by
  rw [assignment,dual o]
  simp only [Refutes,allRows,Trace.Cert,Classical.not_forall,exists_prop,ne_eq]

#print axioms assignment
#print axioms countermodels
end Obstructions
