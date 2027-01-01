import Profiles
namespace Grid
open Envelope

instance (p q : Nat) (z t : Pt) : Decidable (beats p q z t) := by
  unfold beats Before
  infer_instance

/-- Compare by two inclusions. This also handles two empty profile sets. -/
def dominates (L M : List Pt) (x y : Nat) : Bool :=
  M.all fun t => L.any fun z => decide (beats x y z t)

def allGrid (N : Nat) (f : Nat → Nat → Bool) : Bool :=
  (List.range N).all fun i => (List.range N).all fun j => f (i+1) (j+1)

def check (D : Nat) (L M : List Pt) := allGrid (D+1) fun x y =>
  dominates L M x y && dominates M L x y

def selected (D : Nat) (L : List Pt) (z : Pt) :=
  !allGrid (D+1) (fun x y => !(L.contains z && L.all (fun t => decide (beats x y z t))))

theorem onGrid {N f} : allGrid N f = true ↔ ∀ x y, Small N x y → f x y = true := by
  simp only [allGrid,List.all_eq_true,List.mem_range]
  constructor
  · rintro h x y ⟨⟨i,j⟩,u,v⟩
    have := h (x-1) (by omega) (y-1) (by omega)
    rwa [Nat.sub_add_cancel i,Nat.sub_add_cancel j] at this
  · intro h i a j b
    exact h _ _ ⟨⟨by omega,by omega⟩,by omega,by omega⟩

theorem check_exact {D L M} (l : box D L) (m : box D M) :
    check D L M = true ↔ ∀ x y, Pos x y → Same L M x y := by
  rw [← finiteGrid l m,check,onGrid]
  simp only [Bool.and_eq_true,dominates,List.all_eq_true,List.any_eq_true,decide_eq_true_eq]
  constructor
  · intro h x y b i n
    obtain ⟨f,g⟩ := h x y b
    exact ⟨move g f,move f g⟩
  · intro h x y b
    exact ⟨ofSame (h x y b),ofSame (fun i n => (h x y b i n).symm)⟩

theorem selected_exact {D L z} (l : box D L) :
    selected D L z = true ↔ ∃ x y, Pos x y ∧ BestAt L x y z := by
  unfold selected
  simp only [Bool.not_eq_true',Bool.eq_false_iff]
  unfold Ne; rw [onGrid]
  constructor
  · intro h
    apply Classical.byContradiction
    intro n
    apply h
    intro x y b
    have := fun t => n ⟨x,y,b.1,t⟩
    by_cases mz : z ∈ L
    · simpa [mz,BestAt] using this
    · simp [mz]
  · rintro ⟨x,y,b,t⟩ h
    obtain ⟨i,j,s,w⟩ := support l b t
    have := h i j s
    simp [w.1] at this
    obtain ⟨a,m,hb⟩ := this
    exact hb (w.2 _ m)

#eval check 3 [⟨2,0,0⟩] [⟨2,0,0⟩,⟨1,3,1⟩]
#eval selected 3 [⟨2,0,0⟩,⟨1,3,1⟩] ⟨1,3,1⟩
#eval check 5 [⟨3,3,0⟩,⟨1,5,1⟩,⟨5,1,2⟩] [⟨2,4,0⟩,⟨1,5,1⟩,⟨5,1,2⟩]
#print axioms check_exact
#print axioms selected_exact
end Grid
