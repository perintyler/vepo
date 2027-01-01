import LayerReplay
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

def probeOne (ids : Word) (es gs : Edges) :=
  let f := book es ids
  let g := book gs ids
  (Duel.first (table f) (table g) ids (targets ids f) (targets ids g)).map
    fun (c,w) => Test.mk w c (Winners.total (table f) w c)

theorem clear : probeOne ids es gs=none ↔
    Duel.NoWin (visible ids) (expose ids es) (expose ids gs) := by
  rw [probeOne,Option.map_eq_none_iff]
  exact Duel.clearLaw (valid audited) (valid audited) (listedGraph audited) (listedGraph audited)

def Positive (ids : Word) (es gs : Edges) (r : Test) :=
  Reference (visible ids) (expose ids es) r ∧ ¬ Pass (expose ids gs) r

theorem positive (t : probeOne ids es gs=some r) : Positive ids es gs r := by
  unfold probeOne at t
  obtain ⟨⟨i,w⟩,e,rfl⟩ := Option.map_eq_some_iff.mp t
  have l : Checked es ids (book es ids) := audited
  have g : Checked gs ids (book gs ids) := audited
  obtain ⟨o,b,k,v⟩ := Duel.found (valid l) (valid g) (listedGraph l) (listedGraph g) e
  obtain ⟨p,u⟩ := Duel.strict.mp v
  have q := Duel.charge (valid l) o b p
  simp only [Positive,Reference,Pass,q]
  refine ⟨⟨o,b,p⟩,?_⟩
  rintro ⟨m,j,d⟩
  exact u _ _ j.1 (by unfold Before;omega)

def splitTest (ids : Word) (es gs : Edges) :=
  (probeOne ids es gs).or (probeOne ids gs es)

theorem equal : splitTest ids es gs=none ↔ Interval.Equivalent ids es gs := by
  simp only [splitTest,Option.or_eq_none_iff,clear,Interval.Equivalent,Duel.pureLaw]

theorem splitLaw (u : splitTest ids es gs=some r) :
    Positive ids es gs r ∨ Positive ids gs es r := by
  unfold splitTest at u
  cases e : probeOne ids es gs with
  | none => rw [e] at u;exact .inr (positive u)
  | some a =>
    rw [e] at u
    cases u
    exact .inl (positive e)

#print axioms positive
#print axioms equal
#print axioms splitLaw
end Panel
end Envelope
