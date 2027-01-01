import LineCost
namespace Pins
namespace Lines

variable {ms : List Nat} {n : Nat}

/-- It suffices to check coverage and the price test on optimum inputs alone.
    The incumbent is allowed to vary from one certificate to another. -/
def OnBest (ms : List Nat) (n : Nat) :=
  ∃ R : Nat → Input (Sites ms) → Prop, ∀ x, total x (graph ms) = 3*ms.sum + 2*ms.length →
    ∃ i, i < n ∧ R i x ∧ ∃ y, total y (graph ms) ≤
      3*ms.sum + 2*credit (graph ms) (R i)

theorem bestLower (h : Odd ms) (p : OnBest ms n) : bound ms ≤ n := by
  obtain ⟨R,close⟩ := p
  obtain ⟨⟨f,b,s⟩,_⟩ := assemble h
  have eq (i : Fin (bound ms)) : total (f i) (graph ms) = 3*ms.sum + 2*ms.length := by
    rw [identity,edgeCount,Nat.le_antisymm (b i) ((optimal h).1 _)]
  let t i := Classical.choose (close (f i) (eq i))
  have z (i : Fin (bound ms)) :
      t i < n ∧ R (t i) (f i) ∧ ms.length ≤ credit (graph ms) (R (t i)) := by
    obtain ⟨l,a,y,u⟩ := Classical.choose_spec (close (f i) (eq i))
    have := (value h).1 y
    refine ⟨l,a,?_⟩
    unfold t
    omega
  have inj (i j : Fin (bound ms)) (e : t i=t j) : i=j :=
    s i j (Nat.le_trans (z i).2.2 (share (z i).2.1 (by rw [e];exact (z j).2.1)))
  have nd : ((List.finRange (bound ms)).map t).Nodup := List.Pairwise.map _
    (fun i j ne a => ne (inj i j a)) (List.nodup_finRange _)
  have sub : (List.finRange (bound ms)).map t ⊆ List.range n := by
    intro u a
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp a
    exact List.mem_range.mpr (z i).1
  simpa using nd.length_le_of_subset sub

theorem sharp (h : Odd ms) : OnBest ms n ↔ bound ms ≤ n := by
  refine ⟨bestLower h,fun l => ?_⟩
  obtain ⟨p,s,_⟩ := exactTree h
  refine ⟨fun i x => index x (search ms)=i,fun x eq =>
    ⟨_,Nat.lt_of_lt_of_le (address x _) (s ▸ l : leaves (search ms) ≤ n),rfl,x,?_⟩⟩
  have := p x
  rw [eq]
  exact Nat.add_le_add_left (Nat.mul_le_mul_left _ this) _

theorem coverLaw (h : Odd ms) :
    Covers (graph ms) ms.length n ↔ bound ms ≤ n := by
  obtain ⟨p,s,_,l,_⟩ := exactTree h
  refine ⟨l n,fun b => ?_⟩
  refine ⟨fun i y => index y (search ms)=i,fun x =>
    ⟨_,Nat.lt_of_lt_of_le (address x _) (by omega),rfl⟩,?_⟩
  intro i _
  by_cases z : ∃ y, index y (search ms)=i
  · obtain ⟨y,rfl⟩ := z
    exact p y
  exact Nat.le_trans (p (fun _ => false)) (subset (fun y a => False.elim (z ⟨y,a⟩)))

#print axioms bestLower
#print axioms sharp
#print axioms coverLaw
end Lines
end Pins
