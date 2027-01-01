import TagExpanded
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem copiesCount (t : 4≤d) (h : 0<q) (v : Word) :
    ↑(copies ms d p q r v).length=measure (original ms d) d p q r v := by
  rw [←rightCount (by omega : 0<d) h]
  unfold volume copies
  apply sizeFlat
  intro m
  rw [row,List.length_map]
  rfl

def count (ms : Word) (d p q r : Nat) : Int :=
  (texts (query ms d p q r) d).length

theorem countLaw (t : 4≤d) (h : 0<q) :
    count ms d p q r=((outputs ms d d d).map (measure (original ms d) d p q r)).sum := by
  have z : (expanded ms d p q r).length=(texts (query ms d p q r) d).length :=
    cardinal (expandedUnique t) (unique ..) (fun _ => expandedLaw t)
  rw [count,←z]
  exact sizeFlat _ _ _ (copiesCount t h)

#print axioms countLaw
end Tags
end EndTrim
