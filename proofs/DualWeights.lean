import DualDerive
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}

def merge : List Nat → List Nat → List Nat
  | [], zs => zs
  | ys, [] => ys
  | y::ys,z::zs => (y+z)::merge ys zs

theorem addition (f : α → Int) :
    dot f xs (merge ys zs) = dot f xs ys + dot f xs zs := by
  induction xs generalizing ys zs with
  | nil => simp [dot]
  | cons x xs ih =>
    cases ys <;> cases zs <;> simp [merge,dot,ih,Int.mul_add] <;> omega

theorem singleWeight (h : p ∈ ps) :
    ∃ ys, ∀ f : Rule α → Int, dot f ps ys = f p := by
  induction ps with
  | nil => contradiction
  | cons q ps ih =>
    rcases List.mem_cons.mp h with rfl|m
    · exact ⟨[1],fun f => by cases ps <;> simp [dot]⟩
    obtain ⟨ys,e⟩ := ih m
    exact ⟨0::ys,fun f => by simp [dot,e]⟩

def rhs (p : Rule α) : Int := p.demand
def column (x : α) (p : Rule α) := -p.coeff x
def dual (xs : List α) : System (Rule α) :=
  ⟨rhs,1⟩ :: xs.map fun x => ⟨column x,0⟩

theorem weights (t : Derived ps p) :
    ∃ ys, dot rhs ps ys = rhs p ∧ ∀ x, dot (column x) ps ys = column x p := by
  induction t with
  | given h =>
    obtain ⟨ys,e⟩ := singleWeight h
    exact ⟨ys,e _,fun _ => e _⟩
  | mix a b _ _ i j =>
    obtain ⟨ys,m,y⟩ := i
    obtain ⟨zs,n,z⟩ := j
    refine ⟨merge (scale a ys) (scale b zs),?_,fun x => ?_⟩
    · rw [addition,scaled,scaled,m,n]
      simp [rhs,blend]
    rw [addition,scaled,scaled,y,z]
    simp only [column,blend]
    grind

theorem shape : Solves ps ys (dual xs) ↔
    1 ≤ dot rhs ps ys ∧ ∀ x ∈ xs, 0 ≤ dot (column x) ps ys := by
  simp only [Solves,dual,List.forall_mem_cons,List.forall_mem_map,Holds,
    Int.natCast_one,Int.natCast_zero]

theorem witness (e : solve xs ps = none) : ∃ ys, Solves ps ys (dual xs) := by
  obtain ⟨p,d,t,h⟩ := contradiction e
  obtain ⟨ys,l,b⟩ := weights d
  refine ⟨ys,shape.mpr ⟨?_,fun x r => ?_⟩⟩
  · rw [l];unfold rhs;omega
  rw [b];unfold column
  have := h _ r
  omega

#print axioms witness
end Dual
end Counts
