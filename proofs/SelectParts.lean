import OneUnit
namespace Pins
namespace Trade

abbrev Space : List Part → Type
  | [] => Empty
  | p::ps => Sum p.V (Space ps)

def whole : (ps : List Part) → Graph (Space ps)
  | [] => []
  | p::ps => join (copies p.G p.w) (whole ps)

noncomputable def sample : (ps : List Part) → List (Input (Space ps))
  | [] => [fun _ => false]
  | p::ps => cross (pool p) (sample ps)

def weight (ps : List Part) := (ps.map Part.w).sum

/-- Each component is either selected in full or skipped. -/
inductive Choice : List Part → Nat → Nat → Prop
  | empty : Choice [] 0 1
  | skip {ps v c} (p : Part) : Choice ps v c → Choice (p::ps) v c
  | take {ps v c} (p : Part) : Choice ps v c → Choice (p::ps) (p.w+v) (p.n*c)

variable {ps : List Part} {v c : Nat}

theorem rise (p : Part) : (sample (p::ps)).length = p.n * (sample ps).length := by
  rw [sample,volume,poolSize]

theorem populated (ps : List Part) : 0 < (sample ps).length := by
  induction ps with
  | nil => exact Nat.zero_lt_one
  | cons p ps ih => rw [rise]; exact Nat.mul_pos p.pos ih

theorem sharpInput (x : Input (Space ps)) (h : x ∈ sample ps) :
    defect (whole ps) x = weight ps := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    rw [sample] at h
    obtain ⟨u,a,b⟩ := List.mem_flatMap.mp h
    obtain ⟨z,m,rfl⟩ := List.mem_map.mp b
    have e : defect (copies p.G p.w) u = p.w := by
      unfold defect
      rw [repeatCount]
      exact (congrArg (p.w * ·) (poolDefect p a)).trans (Nat.mul_one _)
    exact (errors (G:=copies p.G p.w) (H:=whole ps) (Sum.elim u z)).trans
      (show defect (copies p.G p.w) u + defect (whole ps) z = p.w + weight ps by rw [e,ih z m])

theorem minimum (ps : List Part) (x : Input (Space ps)) :
    weight ps ≤ defect (whole ps) x := by
  induction ps with
  | nil => exact Nat.zero_le _
  | cons p ps ih =>
    rw [whole,errors]
    have u := Nat.le_trans (p.ok (x ∘ Sum.inl)) (valid (x:=x ∘ Sum.inl) rfl)
    have a : p.w ≤ defect (copies p.G p.w) (x ∘ Sum.inl) := by
      unfold defect
      rw [repeatCount]
      simpa only [Nat.mul_one,defect] using Nat.mul_le_mul_left p.w u
    exact Nat.add_le_add a (ih _)

theorem construct (h : Choice ps v c) :
    ∃ t, Closes (whole ps) v t ∧ leaves t = c := by
  induction h with
  | empty => exact ⟨.stop,fun _ => Nat.zero_le _,rfl⟩
  | skip p _ ih =>
    obtain ⟨t,f,b⟩ := ih
    refine ⟨both (.stop : Tree p.V) t,?_,by rw [bothSize,b,leaves,Nat.one_mul]⟩
    have a : Closes (copies p.G p.w) 0 .stop := fun _ => Nat.zero_le _
    have r := combine a f
    rw [Nat.zero_add] at r
    exact r
  | take p _ ih =>
    obtain ⟨t,f,b⟩ := ih
    have a : Closes (copies p.G p.w) p.w p.tree := by
      intro x
      rw [repeatCredit]
      simpa only [Nat.mul_one] using Nat.mul_le_mul_left p.w (p.ok x)
    exact ⟨both p.tree t,combine a f,by rw [bothSize,p.size,b]⟩

#print axioms sharpInput
#print axioms minimum
#print axioms construct
end Trade
end Pins
