import WindowTotal
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def segment (ms : Word) (q i : Nat) := (cells ms q).map (·+i)

theorem inSegment :
    j∈segment ms q i ↔ i≤j ∧ j<i+width ms q := by
  simp only [segment,cells,List.mem_map,List.mem_range]
  exact ⟨by rintro ⟨x,b,e⟩;omega,fun h => ⟨j-i,by omega,by omega⟩⟩

theorem sample (h : i≤q) :
    (segment ms q i).Sublist (List.range ms.length) := by
  apply orderedSub _ List.pairwise_lt_range
  · intro x t
    have := inSegment.mp t
    rw [List.mem_range]
    unfold width at this
    omega
  rw [segment,Inc,List.pairwise_map]
  exact List.pairwise_lt_range.imp (by intros;omega)

theorem within (h : i≤q) :
    hits (cells ms q) (marked ms i)=markers ms ↔
      ∀ j, ms[j]?=some false → i≤j ∧ j<i+width ms q := by
  have t := subCount (A:=fun j => ms[j]?=some false) (sample (ms:=ms) h) List.nodup_range
  rw [total,segment,mapHits] at t
  change hits (cells ms q) (fun x => ms[x+i]?=some false)=_ ↔ _
  rw [t]
  constructor
  · intro y j z
    obtain ⟨b,_⟩ := List.getElem?_eq_some_iff.mp z
    exact inSegment.mp (y j (List.mem_range.mpr b) z)
  exact fun y j _ z => inSegment.mpr (y j z)

#print axioms within
end Window
end Layers
end EndTrim
