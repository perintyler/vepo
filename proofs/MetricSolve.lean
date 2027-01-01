import MetricTest
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}
open Atomic
variable {ts : Word}
open Guarded
variable {q : Guarded.Query}

def solve (q : Query) (ids : Word) (B : Nat) (T U : Winners.Table) :=
  (List.range (width ids+1)).find? (test q ids B T U)

theorem failure (c : Correct q) :
    solve q ids B T U=none ↔
    ¬(Metric ids B T ∧ Metric ids B U ∧ Edits.Same ids (List.range B) T U) := by
  rw [solve,List.find?_eq_none]
  refine ⟨fun e ⟨h,g,p⟩ => e _ (List.mem_range.mpr (Nat.lt_succ_self _))
    ((testLaw c).mpr (finiteWidth h g p)),?_⟩
  exact fun e _ _ t => e (ends ((testLaw c).mp t))

theorem leastWidth (c : Correct q) (e : solve q ids B T U=some m) :
    Road ids B m T U ∧ ∀ l, Road ids B l T U → m≤l := by
  obtain ⟨v,i,b,z,r⟩ := List.find?_eq_some_iff_getElem.mp e
  simp only [List.getElem_range] at z r
  refine ⟨(testLaw c).mp v,fun l w => Nat.le_of_not_gt ?_⟩
  intro f
  have t := r l (by omega)
  simp [(testLaw c).mpr w] at t

theorem exact (c : Correct q) :
    solve q ids B T U=some m ↔ Road ids B m T U ∧ ∀ l, Road ids B l T U → m≤l := by
  refine ⟨leastWidth c,fun ⟨w,h⟩ => ?_⟩
  cases e : solve q ids B T U with
  | none => exact False.elim ((failure c).mp e (ends w))
  | some l =>
    obtain ⟨v,t⟩ := leastWidth c e
    exact congrArg some (Nat.le_antisymm (t m w) (h l v))

theorem verified :
    solve localQuery ids B T U=some m ↔ Road ids B m T U ∧ ∀ l, Road ids B l T U → m≤l :=
  exact Guarded.verified

theorem dagInvariant (w : Road ids B m T U) (a : Anti ids T) : Anti ids U :=
  antiTransfer a (fixedVisible (ends w).1 (ends w).2.1 (ends w).2.2)

#print axioms verified
#print axioms failure
#print axioms dagInvariant
end Width
end Geometry
end Rewire
end Envelope
