import MetricAcross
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

def test (q : Query) (ids : Word) (B : Nat) (T U : Winners.Table) (m : Nat) :=
  let ts := List.range B
  let r := max (SearchWidth.top ids ts T) (SearchWidth.top ids ts U)
  Width.valid ids B T && Width.valid ids B U && Guarded.run q ids ts ts T U &&
    ts.all (fun j => (found q ids B (r+1) m j T).any
      (SearchWidth.equal ids ts (select T U [j])))

theorem testLaw (c : Correct q) :
    test q ids B T U m=true ↔ Road ids B m T U := by
  simp only [test,Bool.and_eq_true,validLaw,Guarded.runLaw c,List.all_eq_true,List.mem_range,
    List.any_eq_true,SearchWidth.equalLaw]
  constructor
  · rintro ⟨⟨⟨h,g⟩,p⟩,s⟩
    apply (productLaw h g p).mpr
    exact fun j z => sound c h (s j z)
  intro w
  obtain ⟨h,g,p⟩ := ends w
  exact ⟨⟨⟨h,g⟩,p⟩,fun _ z => complete c z (SearchWidth.bound (Nat.le_max_left _ _))
    (SearchWidth.bound (Nat.le_max_right _ _)) w⟩

theorem finiteWidth (h : Metric ids B T) (g : Metric ids B U)
    (p : Edits.Same ids (List.range B) T U) : Road ids B (width ids) T U := by
  apply (productLaw h g p).mpr
  intro j _
  refine .move h (splice h g p _) (combine p _) ?_
  have sub : diffs ids (List.range B) T (select T U [j]) ⊆
      (names ids).map (fun i => (i.1,j)) := by
    intro d z
    exact List.mem_map.mpr ⟨(d.1,0),inNames.mpr ⟨(diffLaw.mp z).1.1,rfl⟩,
      Prod.ext rfl (oneColumn z).symm⟩
  have l := (distinct _).length_le_of_subset sub
  rw [List.length_map] at l
  exact l

#print axioms testLaw
#print axioms finiteWidth
end Width
end Geometry
end Rewire
end Envelope
