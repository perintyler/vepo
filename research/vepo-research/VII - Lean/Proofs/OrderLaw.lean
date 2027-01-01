import OrderRestore
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

theorem smallCan (l : xs.length≤1) : can ids k xs=true := by
  cases k <;> simp [can,l]

theorem scan (d : xs.Nodup) (l : xs.length≤k+1) : can ids k xs=true := by
  induction k generalizing xs with
  | zero => exact smallCan l
  | succ k ih =>
    cases xs with
    | nil => exact smallCan (by simp)
    | cons a xs =>
      obtain ⟨u,z⟩ := List.nodup_cons.mp d
      have s : part (a::xs) (eqTo a) false=xs := by
        unfold part
        rw [List.filter_cons,ite_eq_right (by simp [eqTo])]
        apply List.filter_eq_self.mpr
        intro i m
        have v : i≠a := by rintro rfl;contradiction
        simp [v,eqTo]
      have t : part (a::xs) (eqTo a) true ⊆ [a] := by
        intro i v
        simpa [eqTo] using (inside.mp v).2
      rw [can,Bool.or_eq_true]
      refine .inr (List.any_eq_true.mpr ⟨eqTo a,by simp [menu],Bool.and_eq_true_iff.mpr ⟨?_,?_⟩⟩)
      · rw [s]
        exact ih z (Nat.le_of_succ_le_succ l)
      have dd : (part (a::xs) (eqTo a) true).Nodup := d.filter _
      exact smallCan (dd.length_le_of_subset t)

theorem allowed (c : Cut ids q) : q∈menu ids xs := by
  rcases c with ⟨(_|_),rfl⟩|⟨a,t,rfl⟩
  · exact List.mem_cons_self
  · exact List.mem_cons_of_mem _ List.mem_cons_self
  exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _
    (List.mem_append.mpr (.inr (List.mem_map.mpr ⟨a,t,rfl⟩))))

theorem normalLaw (d : xs.Nodup) : Normal ids k xs ↔ can ids k xs=true := by
  refine ⟨?_,normalize d⟩
  intro h
  induction h with
  | leaf _ l => exact scan d l
  | fork q h _ ih =>
    rw [can,Bool.or_eq_true]
    exact .inr (List.any_eq_true.mpr ⟨q,allowed h,Bool.and_eq_true_iff.mpr
      ⟨ih false (d.filter _),ih true (d.filter _)⟩⟩)

#print axioms normalLaw
end OrderedDepth
end Envelope
