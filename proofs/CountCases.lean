import CountSolver
namespace Counts
variable {α : Type} {x : α} {xs : List α} {ys : List Nat}
variable {ps : System α} {p q : Rule α} {y d : Nat}

abbrev Formula (α : Type) := List (System α)

def Models (xs : List α) (ys : List Nat) (cs : Formula α) :=
  ∀ c ∈ cs, ∃ p ∈ c, Holds xs ys p

def plans : Formula α → List (System α)
  | [] => [[]]
  | c::cs => c.flatMap fun p => (plans cs).map (p :: ·)

def search (xs : List α) (cs : Formula α) := (plans cs).findSome? (solve xs)

variable {cs : Formula α}

theorem iffPlan : Models xs ys cs ↔ ∃ ps ∈ plans cs, Solves xs ys ps := by
  induction cs with
  | nil => simp [plans,Solves,Models]
  | cons c cs ih =>
    have first : Models xs ys (c::cs) ↔ (∃ p ∈ c, Holds xs ys p) ∧ Models xs ys cs := by
      simp [Models]
    rw [first,ih,plans]
    constructor
    · rintro ⟨⟨p,m,t⟩,ps,n,s⟩
      refine ⟨p::ps,List.mem_flatMap.mpr ⟨p,m,List.mem_map.mpr ⟨ps,n,rfl⟩⟩,?_⟩
      simpa [Solves] using And.intro t s
    rintro ⟨ps,m,s⟩
    obtain ⟨p,k,n⟩ := List.mem_flatMap.mp m
    obtain ⟨qs,b,rfl⟩ := List.mem_map.mp n
    exact ⟨⟨p,k,s p (by simp)⟩,qs,b,fun q m => s _ (List.mem_cons_of_mem p m)⟩

theorem found (e : search xs cs = some ys) : Models xs ys cs ∧ ys.length=xs.length := by
  obtain ⟨as',ps,bs,t,h,_⟩ := List.findSome?_eq_some_iff.mp e
  exact ⟨iffPlan.mpr ⟨ps,by rw [t];simp,(sound h).1⟩,(sound h).2⟩

theorem missing : search xs cs = none ↔ ∀ ys, ¬ Models xs ys cs := by
  rw [search,List.findSome?_eq_none_iff]
  constructor
  · intro h ys m
    obtain ⟨ps,t,s⟩ := iffPlan.mp m
    exact reject.mp (h ps t) ys s
  intro h ps t
  exact reject.mpr (fun ys s => h ys (iffPlan.mpr ⟨ps,t,s⟩))

#print axioms found
#print axioms missing
end Counts
