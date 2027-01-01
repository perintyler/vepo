import ScaleTrials
namespace Counts
namespace Short
variable {α : Type} {x : α} {xs : List α} {ys : List Nat} {ps : System α}
  {p q : Rule α} {y d k : Nat}

theorem validBid {b : Bid} (e : b ∈ trials x xs ys ps) : 0 < b.1 := by
  rcases List.mem_cons.mp e with rfl|m
  · decide
  rcases List.mem_append.mp m with t|t
  · obtain ⟨_,_,rfl⟩ := List.mem_map.mp t
    exact Nat.zero_lt_one
  obtain ⟨p,v,rfl⟩ := List.mem_map.mp t
  have a : 0 < p.coeff x := of_decide_eq_true (List.mem_filter.mp v).2
  simp [a]

def recover (xs : List α) (x : α) (ps : System α) (ys : List Nat) :=
  (select x xs ys ps).map fun b => b.2 :: scale b.1 ys

def solve : List α → System α → Option (List Nat)
  | [], ps => if ps.all (fun p => p.demand == 0) then some [] else none
  | x::xs, ps => (solve xs (project x ps)).bind (recover xs x ps)

theorem sound (e : solve xs ps = some ys) : Solves xs ys ps ∧ ys.length=xs.length := by
  induction xs generalizing ps ys with
  | nil =>
    rw [solve] at e
    split at e
    · rename_i h;cases e;exact ⟨empty.mpr h,rfl⟩
    contradiction
  | cons x xs ih =>
    rw [solve,Option.bind_eq_some_iff] at e
    obtain ⟨zs,t,z⟩ := e
    obtain ⟨b,q,rfl⟩ := Option.map_eq_some_iff.mp z
    exact ⟨restoreSmall (validBid (List.mem_of_find?_eq_some q)) (chosen q),
      by simp [scale,(ih t).2]⟩

theorem complete (h : Solves xs ys ps) : ∃ zs, solve xs ps = some zs := by
  induction xs generalizing ps ys with
  | nil => exact ⟨[],by simp [solve,empty.mp h]⟩
  | cons x xs ih =>
    obtain ⟨zs,t⟩ := ih (drop h)
    obtain ⟨b,q⟩ := selected (sound t).1
    exact ⟨b.2::scale b.1 zs,by simp [solve,t,recover,q]⟩

theorem reject : solve xs ps = none ↔ ∀ ys, ¬ Solves xs ys ps := by
  constructor
  · intro e zs h
    obtain ⟨_,t⟩ := complete h
    simp [e] at t
  intro no
  cases e : solve xs ps with
  | none => rfl
  | some zs => exact False.elim (no zs (sound e).1)

#print axioms sound
#print axioms reject
end Short
end Counts
