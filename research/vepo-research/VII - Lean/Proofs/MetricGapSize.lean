import MetricGapPair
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
namespace Gap
variable {u : Bool}

theorem size (a : i<m) (k) : (block (starts m) (costs m true) i k).length=m := by
  have p (x y : Nat) (z : y<m) : (costs m true x y).isSome=true := by
    simp [costs,cap,Nat.lt_succ_of_lt z];split <;> rfl
  have t : (starts m).filter
      (fun j => (costs m true i j).isSome && (costs m true j i).isSome)=starts m := by
    apply List.filter_eq_self.mpr
    intro j b
    simp [p j i a,p i j (List.mem_range.mp b)]
  have sameLen (xs : Word) (u : xs.Nodup) :
      (uniqueCells (xs.map fun j => (j,k))).length=xs.length := by
    induction xs with
    | nil => rfl
    | cons x xs ih =>
      obtain ⟨e,v⟩ := List.nodup_cons.mp u
      have z : (x,k)∉xs.map (fun j => (j,k)) := by simp [e]
      simp only [List.map_cons,uniqueCells,z,ite_false,List.length_cons]
      exact congrArg Nat.succ (ih v)
  unfold block
  rw [t,sameLen _ List.nodup_range,List.length_range]

theorem sharp (a : 0<m) :
    Road (starts m) (m+1) k (costs m true) (costs m false) ↔ m≤k := by
  constructor
  · intro r
    have z := needed r 0 (List.mem_range.mpr a) m (by omega)
      (by simp [costs,cap,show 0≠m by omega])
    rwa [size a] at z
  intro b
  apply (exactWidth (metric ..) (metric ..) (pair a) (by omega : 0<k)).mpr
  intro x v j _ _
  rwa [size (List.mem_range.mp v)]

theorem free (a : 0<m) :
    ∃ es, Walk (starts m) (List.range (m+1)) (costs m true) (costs m false) es :=
  Edits.characterization.mpr (pair a)

#print axioms sharp
#print axioms free
end Gap
end Width
end Geometry
end Rewire
end Envelope
