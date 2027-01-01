import EditRoute
namespace Envelope
namespace Edits
open Copies Winners Duel.Data Cells
variable {T U V : Table} {ids ts : Word} {x j : Nat} {k : Nat × Nat} {ds es : List (Nat × Nat)}
open Guarded

theorem allEdits (ids ts T U) : (route ids ts T U).Perm (diffs ids ts T U) :=
  (List.Perm.append_right _ (List.reverse_perm _)).trans (List.filter_append_perm _ _)

theorem finalState (ids ts T U) :
    Agree ids ts (patch T U (route ids ts T U)) U := by
  intro c m
  rw [patchAt]
  split
  · rfl
  rename_i f
  exact Classical.byContradiction (fun h => f ((allEdits ..).mem_iff.mpr (diffLaw.mpr ⟨m,h⟩)))

theorem intermediate (a : Walk ids ts T U ds) (n : ds.Nodup) (i : Nat) :
    Same ids ts T (patch T U (ds.take i)) := by
  induction a generalizing i with
  | done h => exact sameAgree (fun _ _ => by simp [patchAt])
  | @next T V U k ds t w ih =>
    cases i with
    | zero => exact sameAgree (fun _ _ => by simp [patchAt])
    | succ i =>
      obtain ⟨b,d⟩ := List.nodup_cons.mp n
      refine trans t.1 (trans (ih d i) (sameAgree ?_))
      intro c m
      simp only [patchAt,List.take_succ_cons,List.mem_cons]
      by_cases e : c=k
      · subst c
        rw [untouched w t.2.1 b]
        simp
      simp [e,t.2.2.2 _ m e]

def plan (q : Query) (ids ts : Word) (T U : Table) : Option (List Cell) :=
  if Guarded.run q ids ts ts T U &&
      Mixture.stepSize q (Duel.Data.restrict ts T) (Duel.Data.restrict ts U) ids ts == 0
  then some (route ids ts T U)
  else none

theorem planLaw {q : Query} (c : Correct q) :
    plan q ids ts T U = some ds ↔
      (∃ es, Walk ids ts T U es) ∧ route ids ts T U=ds := by
  rw [characterization]
  have e : Guarded.run q ids ts ts T U = true ↔ Same ids ts T U := Guarded.runLaw c
  by_cases a : Same ids ts T U
  · have z := Mixture.zeroLaw c valid valid listedData (law.mp a).2
    simp [plan,e,a,stableLaw a,z]
  simp [plan,e,a]

theorem correct {q : Query} (c : Correct q) (h : plan q ids ts T U = some ds) :
    Walk ids ts T U ds ∧ ds.length = hamming ids ts T U ∧
    (∀ es, Walk ids ts T U es → ds.length ≤ es.length) ∧
    (∀ i, Same ids ts T (patch T U (ds.take i))) ∧ Agree ids ts (patch T U ds) U := by
  obtain ⟨⟨es,w⟩,rfl⟩ := (planLaw c).mp h
  have z := builds (locked w).1 (locked w).2
  exact ⟨z,length ..,fun _ v => Nat.le_trans (Nat.le_of_eq (length ..)) (lower v),
    intermediate z ((allEdits ..).symm.nodup (distinct _)),finalState ids ts T U⟩

theorem noPath {q : Query} (c : Correct q) :
    plan q ids ts T U = none ↔ ¬∃ es, Walk ids ts T U es := by
  rw [← Option.not_isSome_iff_eq_none,Option.isSome_iff_exists]
  simp only [planLaw c]
  grind

#print axioms correct
#print axioms noPath
end Edits
end Envelope
