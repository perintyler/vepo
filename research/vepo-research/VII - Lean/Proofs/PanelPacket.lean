import PanelBit
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

def ceiling (pop : List Edges) (ids : Word) :=
  let f := book pop.flatten ids
  cut ids f f

def start (pop : List Edges) (ids : Word) (late : Nat) :=
  padding pop.flatten (ceiling pop ids)+late

def Origin (pop : List Edges) (ids : Word) (r : Test) :=
  ∃ es∈pop, Reference (visible ids) (expose ids es) r

theorem domain (m : es∈pop) :
    Bound (visible ids) (expose ids es) (ceiling pop ids) :=
  Interval.subBound (bounded audited (.inl rfl))
    (fun _ e => List.mem_flatten.mpr ⟨es,m,e⟩)

theorem safeStart (m : es∈pop) (late : Nat) : Isolated es (start pop ids late) := by
  intro i j e
  exact Nat.lt_of_lt_of_le (pad.2 _ _ (List.mem_flatten.mpr ⟨es,m,e⟩)) (Nat.le_add_right ..)

def printTest (pop : List Edges) (ids : Word) (late : Nat) (r : Test) :=
  render ids (start pop ids late) r

theorem implement (o : Origin pop ids r) (late : Nat) :
    Implements ids (start pop ids late) (ceiling pop ids) r (printTest pop ids late r) := by
  obtain ⟨_,m,v⟩ := o
  exact compiler (domain m) (Nat.le_trans pad.1 (Nat.le_add_right ..)) v

theorem validTest (o : Origin pop ids r) : Admissible ids r := by
  obtain ⟨_,_,u,l,_⟩ := o
  exact ⟨u,l⟩

theorem verified (o : Origin pop ids r) (m : gs∈pop) (late : Nat) :
    verify gs (printTest pop ids late r)=some (bit gs r) := by
  have e := walkLaw (implement o late) (domain m) (safeStart m late)
  have d := validTest o
  have t : verify gs (printTest pop ids late r)=some true ↔ bit gs r=true := by
    rw [verify,replayLaw e.1 yes,e.2,bitLaw d.1,and_iff_left d.2]
  cases h : verify gs (printTest pop ids late r) with
  | none => exact False.elim (noReject h)
  | some b =>
    rw [h,Option.some.injEq] at t
    exact congrArg some (Bool.eq_iff_iff.mpr t)

#print axioms domain
#print axioms implement
#print axioms verified
end Panel
end Envelope
