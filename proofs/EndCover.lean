import EndBase
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

theorem valid (h : (d,w)∈contours ms) : Pattern ms d w := by
  induction ms generalizing d w with
  | nil =>
    simp [contours] at h
    obtain ⟨rfl,rfl⟩ := h
    exact .nil
  | cons b ms ih =>
    cases b
    · rw [contours,List.mem_append] at h
      rcases h with h|h <;> obtain ⟨⟨k,t⟩,m,e⟩ := List.mem_map.mp h <;> cases e
      · exact .short (ih m)
      exact .long (ih m)
    obtain ⟨⟨k,t⟩,m,e⟩ := List.mem_map.mp h
    cases e
    exact .bit (ih m)

def stray (ms : Word) (q : Nat) (c : Nat × Word) (i : Nat) : List Word :=
  if i+c.1≤2*q ∧ (i%2=1 ∨ 0<c.1) then
    cube (meet (base ms q) (place q i (2*q-(i+c.1)) c.2)) else []

def cover (ms : Word) (q : Nat) :=
  (contours ms).flatMap (fun c => (List.range (2*q+1)).flatMap (stray ms q c))

theorem flatLimit (xs : List X) (f : X → List Word) (m : ∀ x∈xs, (f x).length≤n) :
    (xs.flatMap f).length≤xs.length*n := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    rw [List.flatMap_cons,List.length_append,List.length_cons,Nat.succ_mul,Nat.add_comm]
    exact Nat.add_le_add (ih (fun x h => m x (by simp [h]))) (m a (by simp))

theorem coverLimit (guard : Guards ms q g) :
    (cover ms q).length≤2^(ms.count false)*((2*q+1)*2^(ms.length-q-g)) := by
  rw [← howMany]
  apply flatLimit
  rintro ⟨d,w⟩ h
  conv => rhs; rw [← List.length_range (n:=2*q+1)]
  apply flatLimit
  intro i _
  simp only [stray]
  split
  · rename_i z
    rw [cubeSize]
    apply Nat.pow_le_pow_right (by decide)
    have y := phaseLoss (j:=2*q-(i+d)) (standardLaw ms) (standardLaw ms)
      (valid h) guard z.1 z.2
    exact Nat.le_sub_of_add_le y
  simp

#print axioms coverLimit
end EndTrim
