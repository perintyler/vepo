import EndWindow
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat} {l r : Word}

theorem loss (p : Pattern ms 0 u) (z : Pattern ms 0 v) (e : l.length%2=1)
    (m : l.length≤4*q+2*h+1) (b : 4*q+2*h+2*g≤l.length+2*n)
    (a : h+g≤ms.length-q) :
    (meet (overlap q u v) (l++strip n++r)).count true + g ≤ ms.length-q := by
  let S := slots (meet (overlap q u v) (l++strip n++r))
  let T := grid (4*q+2*h) g
  have sub : S++T⊆grid (4*q) (ms.length-q) := by
    intro i y
    rcases List.mem_append.mp y with w|w
    · exact window p z (common.mp w).1
    have := gridLaw.mp w
    rw [gridLaw];omega
  have dis : (S++T).Nodup := by
    refine List.nodup_append.mpr ⟨slotUnique _,(gridSize ..).2,?_⟩
    rintro i x j y rfl
    have := gridLaw.mp y
    have d := switched (common.mp x).2 (by omega) (by omega)
    omega
  have w := dis.length_le_of_subset sub
  rwa [List.length_append,show T.length=g from (gridSize ..).1,(gridSize ..).1,
    show S.length=_ from slotSize _] at w

#print axioms loss
end EndTrim
