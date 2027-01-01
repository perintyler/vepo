import RaySeek
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Decide
open Counts Counts.Alphabet
variable {ids targets : Word} {d : Nat}

variable {B : Nat}

theorem closedValid (h : Valid H I T) : Valid (closed I H) I (close T) := by
  constructor
  · intro x v j
    have e := complete (c:=j) h v
    rw [Option.isSome_iff_exists]
    exact ⟨fun ⟨n,r⟩ => ⟨_,e.1 _ r⟩,fun ⟨n,r⟩ => (e.2 _ r).imp fun _ u => u.1⟩
  intro x v j t
  have e := complete (c:=j) h v
  obtain ⟨k,b,f⟩ := e.2 _ (shortest t).1
  rw [b]
  exact Nat.le_antisymm f ((shortest t).2 _ (e.1 k b))

theorem listClose (v : ∀ i, i∈ids ↔ I i) (a : covers T targets) (h : Valid H I T) :
    Listed I (closed I H) ids (targets++ids) := by
  refine ⟨v,?_⟩
  intro w o l i r
  obtain ⟨x,k⟩ := List.exists_mem_of_ne_nil w (by intro m;subst w;simp at l)
  obtain ⟨n,b|⟨u,rfl,_⟩⟩ := r x k
  · obtain ⟨j,g,_⟩ := (raw h (o _ k)).2 _ b
    exact List.mem_append_left _ (a _ _ _ g)
  exact List.mem_append_right _ ((v _).mpr u)

theorem matchReach :
    Leaves.ReachEq I (closed I H) (closed I G) ↔ Off I H G := by
  refine ⟨?_,completeReach⟩
  intro r x y a b d
  simpa [Reach,closed,Ne.symm d] using r x y a b

def check (T U : Table) (ids targets : Word) (D : Nat) :=
  (Duel.diagnose (close T) (close U) ids (targets++ids) (targets++ids)).isNone &&
  (seek T U ids targets D).isNone && (seek U T ids targets D).isNone

theorem checkLaw (v : ∀ i, i∈ids ↔ I i) (a : covers T targets) (b : covers U targets)
    (r : Bound I H B) (s : Bound I G B) (h : Valid H I T) (g : Valid G I U)
    (p : short T D) (q : short U D) :
    check T U ids targets D=true ↔ Equivalent I H G := by
  simp only [check,Bool.and_eq_true,Option.isNone_iff_eq_none,
    Duel.diagnoseLaw (closedValid h) (closedValid g) (listClose v a h) (listClose v b g)
      (bound r) (bound s),Duel.history (bound r) (bound s),matchReach,
    searchLaw v a b,searchLaw v b a,Menus.law r s,reduction h g p q]
  constructor
  · rintro ⟨⟨⟨k,l⟩,f⟩,y⟩
    exact ⟨k,l,fun xs m c => ⟨fun u => Classical.byContradiction fun z => f xs c ⟨m,u,z⟩,
      fun u => Classical.byContradiction fun z => y xs c ⟨m,u,z⟩⟩⟩
  rintro ⟨k,l,e⟩
  exact ⟨⟨⟨k,l⟩,fun xs c t => t.2.2 ((e xs t.1 c).mp t.2.1)⟩,
    fun xs c t => t.2.2 ((e xs t.1 c).mpr t.2.1)⟩

#print axioms checkLaw
end Decide
end Rays
end LiteralTest
end Envelope
