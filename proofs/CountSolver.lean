import CountRestore
namespace Counts
variable {α : Type} {x : α} {xs : List α} {ys : List Nat}
variable {ps : System α} {p q : Rule α} {y d : Nat}

def solve : List α → System α → Option (List Nat)
  | [], ps => if ps.all (fun p => p.demand == 0) then some [] else none
  | x::xs, ps => (solve xs (project x ps)).map (restore x xs ps)

theorem empty : Solves [] ys ps ↔ ps.all (fun p => p.demand == 0) = true := by
  simp [Solves,Holds,dot]

theorem sound (e : solve xs ps = some ys) : Solves xs ys ps ∧ ys.length=xs.length := by
  induction xs generalizing ps ys with
  | nil =>
    rw [solve] at e
    split at e
    · rename_i h
      cases e
      exact ⟨empty.mpr h,rfl⟩
    contradiction
  | cons x xs ih =>
    rw [solve,Option.map_eq_some_iff] at e
    obtain ⟨zs,t,rfl⟩ := e
    obtain ⟨r,l⟩ := ih t
    exact ⟨raise r,by simp [restore,scale,l]⟩

theorem drop (h : Solves (x::xs) ys ps) : Solves xs ys.tail (project x ps) := by
  cases ys with
  | cons y ys => exact lower h
  | nil =>
    apply lower (y:=0)
    intro p m
    have t := h p m
    cases xs <;> simpa [Holds,dot] using t

theorem complete (h : Solves xs ys ps) : ∃ zs, solve xs ps = some zs := by
  induction xs generalizing ps ys with
  | nil => exact ⟨[],by simp [solve,empty.mp h]⟩
  | cons x xs ih =>
    obtain ⟨zs,t⟩ := ih (drop h)
    exact ⟨restore x xs ps zs,by simp [solve,t]⟩

theorem exactLaw :
    (solve xs ps).isSome = true ↔ ∃ ys, Solves xs ys ps := by
  rw [Option.isSome_iff_exists]
  exact ⟨fun ⟨ys,e⟩ => ⟨ys,(sound e).1⟩,fun ⟨_,h⟩ => complete h⟩

theorem reject : solve xs ps = none ↔ ∀ ys, ¬ Solves xs ys ps := by
  simp [← not_exists,← exactLaw]

#print axioms sound
#print axioms complete
#print axioms exactLaw
#print axioms reject
end Counts
