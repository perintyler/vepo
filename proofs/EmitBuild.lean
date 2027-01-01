import EmitVerdict
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

open Conformance
variable {r : Test} {f : Book} {p : Packet}

def build (lo hi : Edges) (ids : Word) (f : Book) :=
  (Conformance.inspect lo hi ids f).map (Option.map (packet hi ids f))

theorem agrees : (build lo hi ids f).map Option.isNone=Interval.oneBook lo hi ids f := by
  rw [build,←Conformance.agrees]
  cases Conformance.inspect lo hi ids f with
  | none => rfl
  | some t => cases t <;> rfl

def Unreduced (es : Edges) (p : Packet) :=
  maxima (Walk (es++edges p)) p.inputs=p.inputs

theorem distinguishes (v : build lo hi ids f=some (some p)) :
    lo ⊆ hi ∧ Checked hi ids f ∧ Unreduced hi p ∧ Accepts hi p ∧
      ∀ es, es ⊆ lo → Unreduced es p ∧ ¬Accepts es p := by
  obtain ⟨_,t,u⟩ := Option.map_eq_some_iff.mp v
  obtain ⟨r,j,rfl⟩ := Option.map_eq_some_iff.mp u
  rw [j] at t
  obtain ⟨a,h,m,g⟩ := failure t
  have b := (member h m).1
  have y := applyTest h (List.Subset.refl hi) m
  refine ⟨a,h,y.1,y.2.mpr ⟨_,b.2.2,Nat.le_refl _⟩,?_⟩
  intro es i
  have z := applyTest h (i.trans a) m
  exact ⟨z.1,fun w => g (upward b i a (z.2.mp w))⟩

theorem collection (h : Checked hi ids f) (a : es ⊆ hi) :
    (∀ p ∈ (suite ids f).map (packet hi ids f), Accepts es p) ↔
      Substitutable (visible ids) (expose ids es) (expose ids hi) := by
  have b : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded h (.inl rfl)
  rw [full (Interval.subBound b a) b unit unit]
  change _ ↔ Interval.Equivalent ids es hi
  rw [←Conformance.complete h a,List.forall_mem_map]
  exact forall_congr' fun _ => forall_congr' fun m => (applyTest h a m).2

#print axioms agrees
#print axioms distinguishes
#print axioms collection
end EmitGraph
end Envelope
