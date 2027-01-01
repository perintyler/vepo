import EndPhase
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

def contours : Word → List (Nat × Word)
  | [] => [(0,[])]
  | false::ms => (contours ms).map (fun z => (z.1+1,false::z.2)) ++
    (contours ms).map (fun z => (z.1,false::false::z.2))
  | true::ms => (contours ms).map (fun z => (z.1,false::true::z.2))

theorem howMany (ms : Word) : (contours ms).length=2^(ms.count false) := by
  induction ms with
  | nil => rfl
  | cons b ms ih => cases b <;> simp [contours,ih,Nat.pow_succ,Nat.mul_two]

theorem covered (p : Pattern ms d w) : (d,w)∈contours ms := by
  induction p with
  | nil => exact List.mem_cons_self
  | short _ ih => exact List.mem_append_left _ (List.mem_map_of_mem ih)
  | long _ ih => exact List.mem_append_right _ (List.mem_map_of_mem ih)
  | bit _ ih => exact List.mem_map_of_mem ih

def standard : Word → Word
  | [] => []
  | b::ms => false::b::standard ms

theorem standardLaw (ms : Word) : Pattern ms 0 (standard ms) := by
  induction ms with
  | nil => exact .nil
  | cons b ms ih =>
    cases b
    · exact .long ih
    exact .bit ih

theorem only (p : Pattern ms 0 w) : w=standard ms := by
  generalize e : 0=d at p
  induction p with
  | nil => rfl
  | short => omega
  | long _ ih => rw [ih e];rfl
  | bit _ ih => rw [ih e];rfl

#print axioms howMany
end EndTrim
