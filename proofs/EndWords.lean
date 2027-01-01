import EndRestore
import SuffixStates
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def runs : List Bool → List (Nat × Word)
  | [] => [(0,[])]
  | false::ms => (runs ms).map (fun z => (z.1+1,false::z.2)) ++
    (runs ms).map (fun z => (z.1,false::false::z.2))
  | true::ms => (runs ms).map (fun z => (z.1,false::false::z.2)) ++
    (runs ms).map (fun z => (z.1,false::true::z.2))

theorem runLaw : (d,w)∈runs ms ↔ Emits ms d w := by
  induction ms generalizing d w with
  | nil =>
    constructor
    · intro h
      simp [runs] at h
      obtain ⟨rfl,rfl⟩ := h
      exact .nil
    intro h;cases h;exact List.mem_cons_self
  | cons i ms ih =>
    cases i
    · constructor
      · rw [runs,List.mem_append]
        rintro (a|a) <;> obtain ⟨⟨k,t⟩,m,e⟩ := List.mem_map.mp a <;>
          cases e
        · exact .short (ih.mp m)
        exact .long (ih.mp m)
      intro h
      rw [runs,List.mem_append]
      cases h with
      | short a => exact .inl (List.mem_map_of_mem (ih.mpr a))
      | long a => exact .inr (List.mem_map_of_mem (ih.mpr a))
    constructor
    · rw [runs,List.mem_append]
      rintro (a|a) <;> obtain ⟨⟨k,t⟩,m,e⟩ := List.mem_map.mp a <;>
        cases e
      · exact .pair _ (ih.mp m)
      exact .pair _ (ih.mp m)
    intro h
    rw [runs,List.mem_append]
    cases h with
    | pair b a =>
      cases b
      · exact .inl (List.mem_map_of_mem (ih.mpr a))
      exact .inr (List.mem_map_of_mem (ih.mpr a))

def texts (ms : List Bool) (d : Nat) :=
  (((runs ms).filter (fun z => z.1 == d)).map Prod.snd).eraseDups

theorem unique (ms : List Bool) (d : Nat) : (texts ms d).Nodup :=
  CutModel.Alignment.Residual.distinct _

theorem textLaw : w∈texts ms d ↔ Emits ms d w := by
  simp [texts,← runLaw]

#print axioms textLaw
end EndTrim
