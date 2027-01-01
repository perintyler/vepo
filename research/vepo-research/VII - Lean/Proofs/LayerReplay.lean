import LayerHistory
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

open EmitGraph

def compile (lo hi : Edges) (ids : Word) :=
  build lo hi ids (book hi ids)

def verify (es : Edges) (p : Packet) :=
  replay es p (sheets (es++edges p) p.inputs)

variable {p : Packet}

theorem rejected : compile lo hi ids=none ↔ ¬lo ⊆ hi := by
  rw [←Option.map_eq_none_iff (f:=Option.isNone),compile,EmitGraph.agrees,Interval.reject,
    and_iff_left audited]

theorem sameClass : compile lo hi ids=some none ↔
    lo ⊆ hi ∧ Substitutable (visible ids) (expose ids lo) (expose ids hi) := by
  have b : Bound (visible ids) (expose ids hi) (cut ids (book hi ids) (book hi ids)) :=
    bounded audited (.inl rfl)
  by_cases l : lo ⊆ hi
  · have t := Interval.oneLaw (lo:=lo) (hi:=hi) (ids:=ids) (f:=book hi ids)
    rw [←EmitGraph.agrees,and_iff_right l,and_iff_right audited,Interval.interval l] at t
    rw [and_iff_right l,full (Interval.subBound b l) b unit unit]
    change _ ↔ Interval.Equivalent ids lo hi
    rw [compile,←t]
    cases build lo hi ids (book hi ids) with
    | none => simp
    | some r => cases r <;> simp
  simp [rejected.mpr l,l]

theorem yes : Verified es p (sheets (es++edges p) p.inputs) := ⟨coherent,audited⟩

theorem noReject : verify es p ≠ none :=
  fun e => (validation.mp e) yes

theorem closed (v : compile lo hi ids=some (some p)) :
    lo ⊆ hi ∧ verify hi p=some true ∧ ∀ es, es ⊆ lo → verify es p=some false := by
  obtain ⟨l,_,u,y,t⟩ := distinguishes v
  refine ⟨l,(replayLaw u yes).mpr y,?_⟩
  intro es a
  obtain ⟨f,j⟩ := t es a
  cases e : verify es p with
  | none => exact False.elim (noReject e)
  | some r =>
    cases r with
    | false => rfl
    | true => exact False.elim (j ((replayLaw f yes).mp e))

#print axioms rejected
#print axioms sameClass
#print axioms noReject
#print axioms closed
end WalkLayers
end Envelope
