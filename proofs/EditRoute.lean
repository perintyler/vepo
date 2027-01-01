import EditPatch
namespace Envelope
namespace Edits
open Copies Winners Duel.Data Cells
variable {T U V : Table} {ids ts : Word} {x j : Nat} {k : Nat × Nat} {ds es : List (Nat × Nat)}

def uniqueCells : List Cell → List Cell
  | [] => []
  | k::ds => if k ∈ ds then uniqueCells ds else k::uniqueCells ds

theorem uniqueMem : k ∈ uniqueCells ds ↔ k ∈ ds := by
  induction ds with
  | nil => simp [uniqueCells]
  | cons a ds ih =>
    rw [uniqueCells]
    split <;> simp [ih] <;> grind

theorem distinct (ds : List Cell) : (uniqueCells ds).Nodup := by
  induction ds with
  | nil => exact List.nodup_nil
  | cons a ds ih =>
    rw [uniqueCells]
    split
    · exact ih
    exact List.nodup_cons.mpr ⟨by rwa [uniqueMem],ih⟩

def diffs (ids ts : Word) (T U : Table) :=
  uniqueCells ((ids.flatMap fun x => ts.map fun j => (x,j)).filter fun k => get T k != get U k)

theorem diffLaw : k ∈ diffs ids ts T U ↔ InBox ids ts k ∧ get T k ≠ get U k := by
  cases k
  simp [diffs,uniqueMem,InBox]

def hamming (ids ts : Word) (T U : Table) := (diffs ids ts T U).length

theorem lower (a : Walk ids ts T U ds) : hamming ids ts T U ≤ ds.length := by
  apply (distinct _).length_le_of_subset
  intro k t
  obtain ⟨g,e⟩ := diffLaw.mp t
  exact Classical.byContradiction (fun v => e (untouched a g v))

def upBit (T U : Table) (k : Cell) :=
  match get T k,get U k with
  | _,none => true
  | none,some _ => false
  | some m,some n => decide (m ≤ n)

theorem bitLaw : upBit T U k = true ↔ Later (get T k) (get U k) := by
  unfold upBit
  cases get T k <;> cases get U k <;> simp [Later]

def route (ids ts : Word) (T U : Table) :=
  let ds := diffs ids ts T U
  (ds.filter (upBit T U)).reverse ++ ds.filter fun c => !(upBit T U c)

theorem length (ids ts T U) : (route ids ts T U).length = hamming ids ts T U := by
  have y := (List.filter_append_perm (upBit T U) (diffs ids ts T U)).length_eq
  simpa only [route,hamming,List.length_append,List.length_reverse] using y

theorem builds (a : Same ids ts T U) (u : Stable ids ts T U) :
    Walk ids ts T U (route ids ts T U) := by
  let ds := diffs ids ts T U
  let left := ds.filter (upBit T U)
  let right := ds.filter fun c => !(upBit T U c)
  have l : Rising ids ts T U left := by
    intro c m
    obtain ⟨g,f⟩ := List.mem_filter.mp m
    exact ⟨(diffLaw.mp g).1,(diffLaw.mp g).2,bitLaw.mp f⟩
  have r : Rising ids ts U T right := by
    intro c m
    obtain ⟨g,f⟩ := List.mem_filter.mp m
    refine ⟨(diffLaw.mp g).1,Ne.symm (diffLaw.mp g).2,?_⟩
    exact (total _ _).resolve_left (fun t => by simp [bitLaw.mpr t] at f)
  have e : Agree ids ts (patch T U left) (patch U T right) := by
    intro c m
    simp only [patchAt,left,right,ds,List.mem_filter,diffLaw,m,true_and]
    by_cases t : get T c=get U c
    · simp [t]
    cases f : upBit T U c <;> simp [t]
  have n : ds.Nodup := distinct _
  have z : Stable ids ts U T := fun _ m => (u _ ((marked a).mpr m)).symm
  exact joins (climb a u l (List.filter_sublist.nodup n))
    (joins (.done e) (up (symm a) z r (List.filter_sublist.nodup n)))

theorem characterization : (∃ es, Walk ids ts T U es) ↔ Same ids ts T U ∧ Stable ids ts T U :=
  ⟨fun ⟨_,z⟩ => locked z,fun ⟨a,b⟩ => ⟨_,builds a b⟩⟩

#print axioms characterization
#print axioms lower
#print axioms length
end Edits
end Envelope
