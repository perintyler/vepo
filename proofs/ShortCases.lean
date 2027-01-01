import ShortBound
namespace Counts
namespace Short
variable {α : Type} {x : α} {xs : List α} {ys : List Nat} {ps : System α}
  {p q : Rule α} {y d k : Nat}

variable {cs : Formula α}

def search (xs : List α) (cs : Formula α) := (plans cs).findSome? (solve xs)

theorem same : search xs cs = none ↔ Counts.search xs cs = none := by
  simp only [search,Counts.search,List.findSome?_eq_none_iff,reject,Counts.reject]

theorem found (e : search xs cs = some ys) : Models xs ys cs ∧ ys.length=xs.length := by
  obtain ⟨as',ps,bs,t,h,_⟩ := List.findSome?_eq_some_iff.mp e
  exact ⟨iffPlan.mpr ⟨ps,by rw [t];simp,(sound h).1⟩,(sound h).2⟩

def Cap (xs : List α) (k : Nat) (cs : Formula α) := ∀ c ∈ cs, Fits xs k c

theorem fitsPlan (a : Cap xs k cs) (t : ps ∈ plans cs) : Fits xs k ps := by
  induction cs generalizing ps with
  | nil =>
    simp [plans] at t
    subst ps
    simp [Fits]
  | cons c cs ih =>
    obtain ⟨r,m,b⟩ := List.mem_flatMap.mp t
    obtain ⟨rs,n,rfl⟩ := List.mem_map.mp b
    intro p v
    rcases List.mem_cons.mp v with rfl|v
    · exact a _ (by simp) _ m
    exact ih (fun _ z => a _ (List.mem_cons_of_mem _ z)) n p v

theorem size (a : Cap xs k cs) (l : 1 ≤ k) (e : search xs cs = some ys) :
    1+ys.sum ≤ limit k xs.length := by
  obtain ⟨as',ps,bs,t,h,_⟩ := List.findSome?_eq_some_iff.mp e
  exact compact (fitsPlan a (by rw [t];simp)) l h

#print axioms same
#print axioms size
end Short
end Counts
