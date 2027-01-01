import AtomicRoad
namespace Envelope
namespace Atomic
open Edits Winners Duel.Data
variable {T U V A : Table} {ids ts s : Word} {k j x : Nat} {p : Nat → Prop}

theorem decompose : Linked ids ts k T U ↔
    ∀ j ∈ ts, Road ids ts k (· = j) T (select T U [j]) := by
  constructor
  · intro w j _
    have a := project w (Edits.refl ids ts T) j
    rwa [show select T T [j] = T by funext x c; simp [select]] at a
  intro each
  have build : ∀ s : Word, s ⊆ ts → Linked ids ts k T (select T U s) := by
    intro s
    induction s with
    | nil => exact fun _ => .base (fun _ _ => by simp [Edits.get,select])
    | cons j s ih =>
      intro sub
      have w := ih (fun _ m => sub (List.mem_cons_of_mem _ m))
      have r := relax (project (each j (sub (by simp))) (Edits.symm (endpoints w)) j)
      by_cases e : j ∈ s
      · exact .join w (.base (fun _ _ => by simp [Edits.get,select];grind))
      refine .join w (.join (.base ?_) (.join r (.base ?_)))
      · intro c _
        by_cases z : c.2=j <;> simp [Edits.get,select,z,e]
      intro c _
      by_cases z : c.2=j <;> simp [Edits.get,select,z]
  exact .join (build ts (fun _ h => h)) (.base (fun _ m => by simp [Edits.get,select,m.2]))

theorem oneColumn {c : Cell} (d : c ∈ diffs ids ts T (select T U [j])) :
    c.2=j := by
  apply Classical.byContradiction
  intro e
  have n := (diffLaw.mp d).2
  simp [Edits.get,select,e] at n

def names (ids : Word) := uniqueCells (ids.map fun i => (i,0))
def width (ids : Word) := (names ids).length

theorem inNames {c : Cell} : c ∈ names ids ↔ c.1 ∈ ids ∧ c.2 = 0 := by
  cases c; simp [names,uniqueMem];grind

theorem count (n : ids.Nodup) : width ids = ids.length := by
  induction ids with
  | nil => rfl
  | cons x ids ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp n
    have z : (x,0) ∉ ids.map (fun i => (i,0)) := by simp [a]
    simp only [width,names,List.map_cons,uniqueCells,z,↓reduceIte,List.length_cons]
    exact congrArg Nat.succ (ih b)

theorem upper (h : Edits.Same ids ts T U) : Linked ids ts (width ids) T U := by
  apply decompose.mpr
  intro j _
  refine .step (combine h _) ?_ (fun _ m => oneColumn m)
  have sub : diffs ids ts T (select T U [j]) ⊆ (names ids).map (fun i => (i.1,j)) := by
    intro c d
    exact List.mem_map.mpr ⟨(c.1,0),inNames.mpr ⟨(diffLaw.mp d).1.1,rfl⟩,
      Prod.ext rfl (oneColumn d).symm⟩
  have l := (distinct _).length_le_of_subset sub
  rw [List.length_map] at l
  exact l

#print axioms decompose
#print axioms upper
end Atomic
end Envelope
