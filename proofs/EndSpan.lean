import EndStagger
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

theorem cardinal {xs ys : List X} (u : xs.Nodup) (v : ys.Nodup)
    (e : ∀ x, x∈xs ↔ x∈ys) : xs.length=ys.length :=
  Nat.le_antisymm (u.length_le_of_subset (fun _ h => (e _).mp h))
    (v.length_le_of_subset (fun _ h => (e _).mpr h))

theorem staggerSize (a b n : Nat) :
    (meet (twoRuns a b++pad (2*n)) (pad (2*n)++twoRuns a b)).count true=a-n+(b-n) := by
  let xs := grid (2*n) (a-n) ++ grid (2*a+1+2*n) (b-n)
  have h : xs.Nodup := by
    refine List.nodup_append.mpr ⟨(gridSize ..).2,(gridSize ..).2,?_⟩
    rintro i m j p rfl
    have := gridLaw.mp m
    have := gridLaw.mp p
    omega
  have e : xs.length=a-n+(b-n) := by
    rw [List.length_append,(gridSize ..).1,(gridSize ..).1]
  rw [←slotSize,←e]
  apply cardinal (slotUnique _) h
  intro i
  rw [←survivorsLaw,stagger,List.mem_append]

theorem shortCounter :
    (breaks (twoRuns 4 5) 4).length=4 ∧
    (breaks (strip 4++[false,false]++strip 5) 4).length=3 ∧
    (breaks (strip 4++[false]++strip 1++[false]++strip 5) 4).length=5 ∧
    (breaks (strip 4++[false]++strip 1++[false]++strip 5) 6).length=6 := by
  decide +kernel

#print axioms staggerSize
end EndTrim
