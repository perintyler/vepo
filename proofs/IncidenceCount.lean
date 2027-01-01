import IncidencePoint
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

variable {xs ys : Word}

theorem count (h : xs.Nodup) (f : ∀ i∈xs, ∃ j∈ys, R i j)
    (u : ∀ a∈xs, ∀ b∈xs, ∀ c, R a c → R b c → a=b) :
    xs.length≤ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons i xs ih =>
    obtain ⟨j,m,t⟩ := f i (by simp)
    obtain ⟨l,r⟩ := List.nodup_cons.mp h
    have z : xs.length≤(ys.erase j).length := by
      refine ih r ?_ (fun a p b q => u a (by simp [p]) b (by simp [q]))
      intro a p
      obtain ⟨c,g,s⟩ := f a (by simp [p])
      have e : c≠j := by
        rintro rfl
        exact l ((u a (by simp [p]) i (by simp) _ s t) ▸ p)
      exact ⟨_,(List.mem_erase_of_ne e).mpr g,s⟩
    rw [List.length_erase_of_mem m] at z
    have := List.length_pos_of_mem m
    simp only [List.length_cons]
    omega

open Classical in
noncomputable def pick (xs : Word) (P : Nat → Prop) := xs.filter (fun i => decide (P i))

variable {P : Nat → Prop}

theorem pickLaw : i∈pick xs P ↔ i∈xs ∧ P i := by simp [pick]

theorem distinct (p : xs.Nodup) (P : Nat → Prop) : (pick xs P).Nodup :=
  p.sublist List.filter_sublist

theorem partition (xs : Word) (P : Nat → Prop) :
    (pick xs P).length + (pick xs (fun x => ¬P x)).length=xs.length := by
  classical
  induction xs with
  | nil => simp [pick]
  | cons i xs ih =>
    unfold pick at *
    simp only [decide_not] at ih
    by_cases s : P i <;> simp [s] <;> omega

def Touch (R : Graph) (xs : Word) (j : Nat) := ∃ i∈xs, R i j

noncomputable def neighbors (n : Nat) (R : Graph) (xs : Word) :=
  pick (List.range n) (Touch R xs)

theorem neighbor : j∈neighbors n R xs ↔ j<n ∧ ∃ i∈xs, R i j := by
  rw [neighbors,pickLaw,List.mem_range];rfl

theorem inRange (l : x<B) (h : ¬vis n x) :
    x∈List.range' (cutoff n) (B-cutoff n) := by
  unfold vis at h
  exact List.mem_range'.mpr ⟨x-cutoff n,by omega,by omega⟩

#print axioms count
#print axioms partition
end Incidence
end Rewire
end Envelope
