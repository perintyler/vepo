import IncidenceCapacity
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

variable {xs : Word}

def Degree (n d : Nat) (R : Graph) := ∀ i<n,
    ∃ ys : Word, ys.Nodup ∧ d≤ys.length ∧ ∀ j∈ys, j<n ∧ R i j

theorem growth (r : Thin n R) (g : Degree n d R) (p : i<n)
    (q : ∀ j∈xs, j<n) (l : i∉xs) :
    (neighbors n R xs).length + d ≤ (neighbors n R (i::xs)).length + xs.length := by
  obtain ⟨ys,u,a,v⟩ := g i p
  let P := fun j => j∈neighbors n R xs
  have b : (pick ys P).length≤xs.length := by
    apply count (R:=fun j x => x∈xs ∧ R x j) (distinct u _)
    · intro j m
      obtain ⟨x,w,t⟩ := (neighbor.mp (pickLaw.mp m).2).2
      exact ⟨x,w,w,t⟩
    intro j m k t x h z
    obtain ⟨jv,jr⟩ := v j (pickLaw.mp m).1
    obtain ⟨kv,kr⟩ := v k (pickLaw.mp t).1
    exact r i p x (q x h.1) (fun e => l (e.symm ▸ h.1)) j jv k kv jr kr h.2 z.2
  have c : (neighbors n R xs ++ pick ys (fun j => ¬P j)).Nodup := by
    refine List.nodup_append.mpr ⟨distinct List.nodup_range _,distinct u _,?_⟩
    rintro j m _ t rfl
    exact (pickLaw.mp t).2 m
  have z : neighbors n R xs ++ pick ys (fun j => ¬P j) ⊆ neighbors n R (i::xs) := by
    intro j m
    rcases List.mem_append.mp m with t|t
    · obtain ⟨y,x,w,h⟩ := neighbor.mp t
      exact neighbor.mpr ⟨y,x,List.mem_cons_of_mem _ w,h⟩
    obtain ⟨y,h⟩ := v _ (pickLaw.mp t).1
    exact neighbor.mpr ⟨y,i,by simp,h⟩
  have e := c.length_le_of_subset z
  rw [List.length_append] at e
  have := partition ys P
  omega

theorem expansion (r : Thin n R) (g : Degree n d R) (a : xs.Nodup) (p : ∀ i∈xs, i<n) :
    xs.length*(2*d+1) ≤ 2*(neighbors n R xs).length + xs.length*xs.length := by
  induction xs with
  | nil => simp
  | cons i xs ih =>
    obtain ⟨l,u⟩ := List.nodup_cons.mp a
    have q := fun j t => p j (List.mem_cons_of_mem _ t)
    have v := growth r g (p i (by simp)) q l
    have := ih u q
    simp only [List.length_cons,Nat.add_mul,Nat.mul_add,Nat.mul_one,Nat.one_mul] at *
    omega

#print axioms expansion
end Incidence
end Rewire
end Envelope
