import HornCompare
namespace Envelope
namespace Support
open Copies Binary Winners
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs : Word}
  {i j x n k B : Nat} {T U : Table}

open Duel.Data

def accepts (ids targets : Word) (T : Table) : Bool :=
  ids.all fun x =>
    restrict targets T x x == some 0 &&
      targets.all fun y =>
        match T x y with
        | none => true
        | some k => decide (k ≤ 2) && (decide (x=y) || (decide (0<k) && !(ids.contains y)))

theorem entry (a : accepts ids ls T = true) (e : row ids ls T x i n) :
    n≤2 ∧ (x=i ∨ (0<n ∧ i ∉ ids)) := by
  obtain ⟨m,t⟩ := e
  have r : i ∈ ls := by
    by_cases p : i ∈ ls
    · exact p
    simp [restrict,p] at t
  simp only [restrict,ite_eq_left r] at t
  simp only [accepts,List.all_eq_true,Bool.and_eq_true] at a
  have z := (a x m).2 i r
  simpa [t] using z

theorem acceptLaw (a : accepts ids ls T = true) :
    Flat (visible ids) (row ids ls T) := by
  refine ⟨⟨fun x m => ⟨m,?_⟩,fun x i e => ?_⟩,?_,?_⟩
  · simp only [accepts,List.all_eq_true,Bool.and_eq_true,beq_iff_eq] at a
    exact (a x m).1
  · have := entry a e;omega
  · rintro x i _ mi ⟨n,e⟩
    exact (entry a e).2.resolve_right (fun z => z.2 mi)
  exact fun _ _ _ y => (entry a (shortest y).1).1

def run (ids ls rs : Word) (T U : Table) : Option (Option Word) :=
  if accepts ids ls T && accepts ids rs U then
    some (compare (restrict ls T) (restrict rs U) ids ls rs)
  else none

theorem runLaw : run ids ls rs T U = some none ↔
    accepts ids ls T = true ∧ accepts ids rs U = true ∧
    Substitutable (visible ids) (row ids ls T) (row ids rs U) := by
  simp only [run,Bool.and_eq_true]
  split
  · rename_i z
    have a := acceptLaw z.1
    have b := acceptLaw z.2
    rw [full (bounded (.inl rfl)) (bounded (.inr rfl)) a.diag b.diag,
      Option.some.injEq,compareNone a b valid valid listedData listedData]
    simp [z]
  rename_i z
  simp only [reduceCtorEq]
  exact ⟨False.elim,fun f => z ⟨f.1,f.2.1⟩⟩

theorem runWitness (e : run ids ls rs T U = some (some w)) :
    Fault (visible ids) (row ids ls T) (row ids rs U) ids.length w ∧
      ¬ Substitutable (visible ids) (row ids ls T) (row ids rs U) := by
  simp only [run,Bool.and_eq_true] at e
  split at e
  · rename_i z
    have a := acceptLaw z.1
    have b := acceptLaw z.2
    have f := compareSome a b valid valid listedData listedData (Option.some.inj e)
    refine ⟨f,fun s => f.2.2.2 ?_⟩
    exact (full (bounded (.inl rfl)) (bounded (.inr rfl)) a.diag b.diag).mp s w f.1 (size f.2.1)
  contradiction

#print axioms runLaw
#print axioms runWitness

end Support
end Envelope
