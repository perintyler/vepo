import CutTrace
namespace CutModel
namespace Residue

def Sub (l : Tests) (A : Test) := ∀ i b, gave l i b → A i b
def Width (T : Family) (k : Nat) :=
  ∀ A, ¬Allows T A → ∃ l : Tests, l.length≤k ∧ Sub l A ∧ ¬Allows T (gave l)

variable {T : Family} {A : Test} {k : Nat}

theorem widthTwo (h : ∀ A, Compatible T A → Allows T A) : Width T 2 := by
  intro A u
  apply Classical.byContradiction
  intro c
  apply u
  apply h
  intro i a j b p q
  have t : Allows T (gave [(i,a),(j,b)]) :=
    Classical.byContradiction (fun d => c ⟨_,Nat.le_refl _,by simp [Sub,gave];grind,d⟩)
  exact always t i a j b (by simp [gave]) (by simp [gave])

def Union (F : Bits → Family) (vs : List Bits) : Family :=
  fun x => ∃ v∈vs, F v x

theorem unionWidth (F : Bits → Family) (vs : List Bits)
    (h : ∀ v, Width (F v) k) : Width (Union F vs) (k*vs.length) := by
  intro A p
  induction vs with
  | nil => exact ⟨[],by simp [Sub,gave,Allows,Union]⟩
  | cons v vs ih =>
    have a : ¬Allows (F v) A := by
      rintro ⟨x,t,b⟩
      exact p ⟨x,⟨v,by simp,t⟩,b⟩
    have b : ¬Allows (Union F vs) A := by
      rintro ⟨x,⟨u,m,t⟩,c⟩
      exact p ⟨x,⟨u,by simp [m],t⟩,c⟩
    obtain ⟨l,r,s,t⟩ := h v _ a
    obtain ⟨m,e,f,g⟩ := ih b
    refine ⟨l++m,by rw [List.length_append,List.length_cons,Nat.mul_succ];omega,?_,?_⟩
    · intro i u w
      exact (List.mem_append.mp w).elim (s i u) (f i u)
    rintro ⟨x,⟨z,d,y⟩,q⟩
    rcases List.mem_cons.mp d with rfl|a
    · exact t ⟨x,y,fun i u w => q i u (List.mem_append.mpr (.inl w))⟩
    exact g ⟨x,⟨z,a,y⟩,fun i u w => q i u (List.mem_append.mpr (.inr w))⟩

#print axioms unionWidth
end Residue
end CutModel
