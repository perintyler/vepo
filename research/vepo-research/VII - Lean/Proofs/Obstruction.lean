import Crossing
namespace Groups

/-- Enumerate the possible child lists without a feasibility filter. -/
def choices : List Nat → List (List Nat × List Nat)
  | [] => [([],[])]
  | i::is => (choices is).flatMap fun z =>
    [(i::z.1,z.2),(z.1,i::z.2), (1::z.1,(i-1)::z.2)]

theorem included {xs ys zs} (h : Cut xs ys zs) : (ys,zs) ∈ choices xs := by
  induction h with
  | nil => simp [choices]
  | left _ ih | right _ ih | peel _ ih =>
    rw [choices,List.mem_flatMap]
    exact ⟨_,ih,by simp⟩

def pass (t : Nat) (xs : List Nat) : Bool :=
  decide (xs.sum ≤ 2^t) && (List.range (t+2)).all (fun k => decide (big k xs ≤ u t k))

theorem passes {t xs} (p : Plan t xs) : pass t xs = true := by
  simp only [pass,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true]
  exact ⟨volume p,fun k _ => bound p k⟩

theorem impossible {t xs}
    (fail : (choices xs).any (fun z => pass t z.1 && pass t z.2) = false) :
    ¬ Plan (t+1) xs := by
  intro p
  cases p with
  | ask h a b =>
    have yes : (choices xs).any (fun z => pass t z.1 && pass t z.2) = true :=
      List.any_eq_true.mpr ⟨_,included h,by simp [passes a,passes b]⟩
    rw [fail] at yes
    contradiction

theorem mixed : pass 4 [3,4,4,5] = true ∧ ¬ Plan 4 [3,4,4,5] :=
  ⟨by decide,impossible (by decide)⟩

#print axioms mixed
end Groups
