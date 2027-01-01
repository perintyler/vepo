import RookProbe
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

def fee (M n : Nat) (p : Probe) :=
  if p.1<M then if p.2<n then [p.1] else [p.1,p.1] else []

def pay (M n : Nat) (bs : List Probe) := bs.flatMap (fee M n)

theorem budget (M n : Nat) (bs : List Probe) :
    (pay M n bs).length+(pay n M (flip bs)).length≤2*bs.length := by
  unfold pay flip
  induction bs with
  | nil => simp
  | cons p bs ih =>
    simp only [List.flatMap_cons,List.length_append,List.length_cons,List.map_cons]
    have r : (fee M n p).length+(fee n M p.swap).length≤2 := by
      simp only [fee,Prod.fst_swap,Prod.snd_swap]
      split <;> split <;> simp_all
    omega

theorem untested (a : i<M) (z : (pay M n bs).count i=0) :
    ∀ j, localTo bs i j := by
  intro j p m g
  have e : i∈fee M n p := by
    rw [fee,ite_eq_left (g.symm ▸ a)]
    split <;> simp [g]
  exact False.elim (List.count_eq_zero.mp z (List.mem_flatMap.mpr ⟨p,m,e⟩))

theorem leaf (a : i<M) (b : (pay M n bs).count i=1) :
    ∃ j, j<n ∧ localTo bs i j ∧ (i,j)∈bs := by
  induction bs with
  | nil => simp [pay] at b
  | cons p bs ih =>
    have e : pay M n (p::bs)=fee M n p++pay M n bs := rfl
    rw [e,List.count_append] at b
    by_cases h : p.1=i
    · by_cases t : p.2<n
      · simp [fee,t,h,a] at b
        refine ⟨p.2,t,?_,List.mem_cons.mpr (Or.inl (by simp [← h]))⟩
        intro q m u
        rcases List.mem_cons.mp m with rfl|l
        · rfl
        exact untested a b _ _ l u
      simp [fee,t,h,a] at b;omega
    have y : (fee M n p).count i=0 := by
      rw [List.count_eq_zero]
      unfold fee
      split <;> try split
      all_goals simp [Ne.symm h]
    obtain ⟨j,v,k,r⟩ := ih (by omega)
    refine ⟨j,v,?_,List.mem_cons_of_mem _ r⟩
    intro q m u
    rcases List.mem_cons.mp m with rfl|l
    · contradiction
    exact k _ l u

#print axioms leaf
end Rook
