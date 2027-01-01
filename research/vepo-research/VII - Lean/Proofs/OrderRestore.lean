import OrderNormal
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

theorem exchange (q t : Test) (u v : Bool) :
    part (part xs q u) t v=part (part xs t v) q u := by
  simp only [part,List.filter_filter]
  simp [Bool.and_comm]

theorem restore (d : xs.Nodup) (p : Normal ids k (part xs (eqTo a) false)) :
    Normal ids (k+1) xs := by
  induction k generalizing xs with
  | zero =>
    cases p with
    | leaf h l => exact addLeaf d h l
  | succ k ih =>
    cases p with
    | leaf h l => exact addLeaf d h l
    | fork q h r =>
      refine .fork q h ?_
      intro v
      apply ih (xs:=part xs q v) (d.filter _)
      rw [exchange]
      exact r v

theorem only (d : xs.Nodup) (l : xs.length≤1) : Normal ids k xs := by
  cases xs with
  | nil => exact .leaf (by simp [Flat]) (by simp)
  | cons i xs =>
    have : xs=[] := List.eq_nil_of_length_eq_zero (by rw [List.length_cons] at l;omega)
    subst xs
    exact small d (List.Subset.refl _)

theorem classify (p : q∈menu ids xs) :
    Cut ids q ∨ ∃ a, q=eqTo a := by
  simp only [menu,List.mem_cons,List.mem_append,List.mem_map] at p
  rcases p with rfl|rfl|(⟨a,_,rfl⟩|⟨a,u,rfl⟩)
  · exact .inl (.inl ⟨_,rfl⟩)
  · exact .inl (.inl ⟨_,rfl⟩)
  · exact .inr ⟨a,rfl⟩
  exact .inl (.inr ⟨a,u,rfl⟩)

theorem normalize (d : xs.Nodup) (a : can ids k xs=true) : Normal ids k xs := by
  induction k generalizing xs with
  | zero => exact only d (by simpa [can] using a)
  | succ k ih =>
    rw [can,Bool.or_eq_true,decide_eq_true_eq] at a
    rcases a with l|z
    · exact only d l
    obtain ⟨q,t,e⟩ := List.any_eq_true.mp z
    obtain ⟨l,r⟩ := Bool.and_eq_true_iff.mp e
    rcases classify t with c|⟨i,rfl⟩
    · apply Normal.fork q c
      rintro (_|_)
      · exact ih (d.filter _) l
      exact ih (d.filter _) r
    exact restore d (ih (d.filter _) l)

#print axioms restore
#print axioms normalize
end OrderedDepth
end Envelope
