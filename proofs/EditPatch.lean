import EditWalk
namespace Envelope
namespace Edits
open Copies Winners Duel.Data Cells
variable {T U V : Table} {ids ts : Word} {x j : Nat} {k : Nat × Nat} {ds es : List (Nat × Nat)}

def patch (T U : Table) (ds : List Cell) : Table := fun x j =>
  if (x,j) ∈ ds then U x j else T x j

theorem patchAt (T U : Table) (ds : List Cell) (k : Cell) :
    get (patch T U ds) k = if k ∈ ds then get U k else get T k := by
  simp [get,patch]

theorem patchPaths (a : Same ids ts T U) (ds : List Cell) :
    PathsAt ids ts T (patch T U ds) := by
  intro x j h g
  by_cases e : (x,j) ∈ ds
  · have z := (law.mp a).1 x j h g
    simpa [Reach,row,Duel.Data.restrict,patch,e] using z
  simp [Reach,row,Duel.Data.restrict,patch,e]

def Rising (ids ts : Word) (T U : Table) (ds : List Cell) :=
  ∀ k ∈ ds, InBox ids ts k ∧ get T k ≠ get U k ∧ Later (get T k) (get U k)

theorem partialSame (a : Same ids ts T U) (u : Stable ids ts T U)
    (g : Rising ids ts T U ds) : Same ids ts T (patch T U ds) := by
  have d : Slows ids ts T (patch T U ds) := by
    intro k _
    rw [patchAt];split
    · rename_i e
      exact (g _ e).2.2
    exact laterSelf _
  refine (slowLaw d).mpr ⟨patchPaths a ds,fun k m => ?_⟩
  rw [patchAt,← u k m]
  simp

theorem up (a : Same ids ts T U) (u : Stable ids ts T U)
    (g : Rising ids ts T U ds) (n : ds.Nodup) :
    Walk ids ts (patch T U ds) T ds := by
  induction ds with
  | nil => exact .done (by simp [Agree,patchAt])
  | cons k ds ih =>
    obtain ⟨f,t⟩ := List.nodup_cons.mp n
    have r : Rising ids ts T U ds := fun c m => g _ (List.mem_cons_of_mem _ m)
    have y := g k (by simp)
    refine .next ⟨trans (symm (partialSame a u g)) (partialSame a u r),y.1,?_,?_⟩ (ih r t)
    · simpa [patchAt,f] using Ne.symm y.2.1
    intro c _ v
    simp [patchAt,v]

theorem climb (a : Same ids ts T U) (u : Stable ids ts T U)
    (g : Rising ids ts T U ds) (n : ds.Nodup) :
    Walk ids ts T (patch T U ds) ds.reverse := backward (up a u g n)

#print axioms climb
end Edits
end Envelope
