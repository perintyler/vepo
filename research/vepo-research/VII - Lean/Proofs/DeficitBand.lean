import DeficitSum
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Deficit

variable {xs : List X}

abbrev legal (r : X × S → Prop) := Subtype r
abbrev sectionAt (r : X × S → Prop) (x : X) := fun s => r (x,s)
def includeAt (r : X × S → Prop) (x : X) (z : Subtype (sectionAt r x)) :
    legal r := ⟨(x,z.val),z.property⟩

noncomputable def row (x : X) (a : Feature S) := tensor a (test (atom x))
noncomputable def band (x : X) (ms : List (Feature S)) := ms.map (row x)
noncomputable def stripes (xs : List X) (ms : List (Feature S)) :=
  xs.flatMap (fun x => band x ms)

theorem rowValue (x : X) (a : Feature S) (s : S) : row x a (x,s)=a s := by
  simp [row,tensor,test,atom,bit,Rat.mul_one]

theorem away (x y : X) (a : Feature S) (s : S) (n : y≠x) : row x a (y,s)=0 := by
  simp [row,tensor,test,atom,bit,n,Rat.mul_zero]

theorem extract (r : X × S → Prop) (x : X) (ms : List (Feature S)) :
    imageCols (includeAt r x) (imageCols Subtype.val (band x ms)) =
      imageCols (fun s : Subtype (sectionAt r x) => s.val) ms := by
  simp only [imageCols,band,List.map_map]
  apply List.map_congr_left
  intro a _
  funext s
  exact rowValue x a s.val

theorem bandRank (r : X × S → Prop) (x : X) (ms : List (Feature S)) :
    onRows r (band x ms)=onRows (sectionAt r x) ms := by
  unfold onRows
  rw [← extract,eq_comm,imageRank]
  intro f p v z
  rcases z with ⟨⟨y,s⟩,m⟩
  by_cases e : y=x
  · subst y;exact v ⟨s,m⟩
  apply Classical.byContradiction
  intro k
  obtain ⟨_,t,b⟩ := nonzero p k
  obtain ⟨_,l,rfl⟩ := List.mem_map.mp t
  obtain ⟨a,_,rfl⟩ := List.mem_map.mp l
  exact b (away x y a s e)

#print axioms bandRank
end Deficit
end Schedule
end Shared
