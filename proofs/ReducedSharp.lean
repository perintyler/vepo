import FanCosts
namespace Envelope
namespace Arms
variable {B j r d m M : Nat}

theorem fanSwitch (b : 2 < B) (p : 0 < j) (g : 0 < r)
    (lo : (r+1)*d < r*j) (hi : r*j < (r+1)*(d+1)) :
    Picks (Path (fan B j r) (arms d)) (stars B j r) 2 ∧
    Picks (Path (fan B j r) (arms (d+1))) (stars B j r) 0 := by
  obtain ⟨_,s,l⟩ := fanCosts b p g d
  obtain ⟨t,_,u⟩ := fanCosts b p g (d+1)
  have len : 2 ≤ (stars B j r).length := by simp [stars,ports];omega
  have e : (r+1)*(d+1)=(r+1)*d+(r+1) := Nat.mul_succ (r+1) d
  have f : (r+1)*(d+1+1)=(r+1)*(d+1)+(r+1) := Nat.mul_succ (r+1) (d+1)
  refine ⟨⟨len,_,s,fun i k q => ?_⟩,len,_,t,fun i k q => ?_⟩
  · have := l i k q
    unfold Before
    omega
  · have := u i k q
    unfold Before
    omega

theorem fit (h : Enough d (r+1) M) (g : 0 < r) :
    ∃ j, 0 < j ∧ r+1+j ≤ M ∧ (r+1)*d < r*j ∧ r*j < (r+1)*(d+1) := by
  obtain ⟨a,t⟩ := h
  rw [Nat.add_sub_cancel,Nat.mul_comm r] at t
  have l := (Nat.div_lt_iff_lt_mul g).mpr t
  refine ⟨(r+1)*d/r+1,Nat.succ_pos _,by omega,Nat.lt_mul_div_succ _ g,?_⟩
  have := Nat.mul_div_le ((r+1)*d) r
  rw [Nat.mul_succ,Nat.mul_succ]
  omega

def Reduced (d m M : Nat) := ∃ E, Legal tips E ∧ Size E M ∧ Separate tips (history d) E ∧
  Separate tips (history (d+1)) E ∧ ∃ w, Over (fun x => tips x ∨ E.fresh x) w ∧
    (maxima (Path E (history d)) w).length=m ∧
    ¬ ∀ c, Picks (Path E (history d)) (maxima (Path E (history d)) w) c ↔
      Picks (Path E (history (d+1))) (maxima (Path E (history (d+1))) w) c

theorem reducedLower (a : 0 < d) (h : Reduced d m M) : 2 ≤ m ∧ Enough d m M := by
  obtain ⟨E,l,f,s,t,w,o,len,no⟩ := h
  have b : 0 < d+1 := by omega
  have u := compare a l s o
  have v := compare b l t o
  have eq := maximaEq d (d+1) E w
  rw [u.1] at len
  have s' := restrictSep a s
  have t' := restrictSep b t
  subst m
  apply Classical.byContradiction
  intro fail
  apply no
  intro c
  rw [u.2.2 c,v.2.2 c]
  constructor
  · intro p
    rw [← eq]
    exact Classical.byContradiction (fun z => fail ⟨p.1,changeCost l f s' t'
      (Nat.le_refl _) (by omega) (freeMax _ _) p z⟩)
  intro p
  rw [eq] at fail ⊢
  exact Classical.byContradiction (fun z => fail ⟨p.1,changeCost l f t' s'
    (by omega) (Nat.le_refl _) (freeMax _ _) p z⟩)

theorem reducedSharp (a : 0 < d) (m M : Nat) :
    Reduced d m M ↔ 2 ≤ m ∧ Enough d m M := by
  refine ⟨reducedLower a,?_⟩
  rintro ⟨h,cost⟩
  cases m with
  | zero => omega
  | succ r =>
    have g : 0 < r := by omega
    obtain ⟨j,p,len,lo,hi⟩ := fit cost g
    let B := bound (d+1)
    have big : 2 < B := by unfold B bound;omega
    have avoid {i : Nat} (u : 0 < i) (v : bound i ≤ B) :
        Separate tips (history i) (fan B j r) := by
      refine ⟨(fanSep (d:=i) big).1,fun x z n q => ⟨q.1,?_⟩⟩
      exact fun z => Nat.not_le_of_gt ((bounded u).row _ _ _ q).2 (Nat.le_trans v z.1)
    have s := avoid a (by unfold B bound;omega)
    have t := avoid (i:=d+1) (by omega) (Nat.le_refl _)
    have l := fanLegal (r:=r) big p
    have o : Over (fun x => tips x ∨ (fan B j r).fresh x) (stars B j r) :=
      fun _ y => .inr (inStar y).2
    obtain ⟨xs,u,q⟩ := size B (j+r)
    have v := compare a l s o
    have y := compare (by omega) l t o
    refine ⟨_,l,⟨xs,by omega,q⟩,s,t,_,o,?_,?_⟩
    · rw [v.1,fixedMax (fanFree big p)]
      simp [stars,ports]
    intro eq
    have z := (v.2.2 2).symm.trans ((eq 2).trans (y.2.2 2))
    rw [fixedMax (fanFree big p),fixedMax (fanFree big p)] at z
    obtain ⟨left,_,_,right⟩ := fanSwitch big p g lo hi
    obtain ⟨_,_,winner⟩ := z.mp left
    have := (unique winner right).1
    omega

#print axioms fanSwitch
#print axioms reducedSharp
end Arms
end Envelope
