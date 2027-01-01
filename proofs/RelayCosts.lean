import PortPrices
namespace Envelope
namespace Arms
variable {B j r u d x c n : Nat}

theorem twoPrices {H : Row} {w : Word} {k T : Nat}
    (h : ∀ x ∈ w, let a := if x < T then k else k+1
      H x c a ∧ ∀ i, H x c i → a ≤ i) :
    let m := w.length*k+(w.filter fun x => decide (T ≤ x)).length
    Sum H w c m ∧ ∀ n, Sum H w c n → m ≤ n := by
  induction w with
  | nil => simp [Sum]
  | cons x w ih =>
    obtain ⟨t,q⟩ := h x (by simp)
    obtain ⟨s,l⟩ := ih (fun _ m => h _ (List.mem_cons_of_mem _ m))
    refine ⟨⟨_,_,t,s,?_⟩,?_⟩
    · by_cases a : x < T
      · simp [Nat.succ_mul,Nat.not_le.mpr a,a];omega
      simp [Nat.succ_mul,Nat.le_of_not_gt a,a];omega
    rintro _ ⟨i,y,p,z,rfl⟩
    have := q _ p
    have := l _ z
    by_cases a : x < T
    · simp [Nat.succ_mul,Nat.not_le.mpr a,a] at *;omega
    simp [Nat.succ_mul,Nat.le_of_not_gt a,a] at *;omega

theorem above (g : u ≤ r) :
    ((ports B j r).filter fun x => decide (B+j+u ≤ x)).length = r-u := by
  have split : ports B j r = List.range' (B+j) u ++ List.range' (B+j+u) (r-u) := by
    simp [ports,Nat.add_sub_of_le g]
  rw [split,List.filter_append,List.filter_eq_nil_iff.mpr ?_,List.filter_eq_self.mpr ?_]
  · simp
  · intro x a
    simp [List.mem_range'] at a
    obtain ⟨_,_,_⟩ := a
    simp;omega
  · intro x a
    simp [List.mem_range'] at a
    obtain ⟨_,_,_⟩ := a
    simp;omega

theorem relayCosts (b : 2 < B) (p : 2 ≤ j) (g : 0 < r) (h : u ≤ r) (d : Nat) :
    let H := Path (relay B j r u) (arms d)
    let base := (r+1)*(d+1)+(r-u)
    Sum H (stars B j r) 0 (r+1+r*j) ∧ Sum H (stars B j r) 2 base ∧
    ∀ i m, Sum H (stars B j r) i m →
      (i=0 ∧ r+1+r*j ≤ m) ∨ (i=2 ∧ base ≤ m) := by
  obtain ⟨s,l⟩ := constantCost (w:=ports B j r)
    (fun _ a => (portPrices (d:=d) (u:=u) b p a).1)
  obtain ⟨t,v⟩ := twoPrices (T:=B+j+u) (k:=d+1) (w:=ports B j r)
    (fun _ a => (portPrices (d:=d) (u:=u) b p a).2)
  have len : (ports B j r).length=r := by simp [ports]
  rw [above h] at t v
  rw [len] at s l t v
  have a : (relay B j r u).fresh (B+j+r) := ⟨by omega,by omega⟩
  have m : 0 ∈ (relay B j r u).parents (B+j+r) := by simp [relay]
  have z : tips 0 := by unfold tips;omega
  refine ⟨⟨1,_,.step a m (.old ⟨z,.inl ⟨rfl,rfl⟩⟩),s,by rw [Nat.mul_succ];omega⟩,
    ⟨d+1,_,.step a m (.old ⟨z,.inr ⟨rfl,rfl⟩⟩),t,by rw [Nat.succ_mul];omega⟩,?_⟩
  intro i k w
  have out := offWord (relayFree b p) (by simp [stars,ports];omega) w
  obtain ⟨y,jj,e,f,rfl⟩ := w
  rcases (branch (relaySep b) a).mp e with w|⟨q,ww,k,vv,eq⟩
  · exact False.elim (out (by simp [stars,w.1]))
  simp [relay] at ww
  subst q
  have := (fromOld (relaySep b) z).mp vv
  rcases this.2 with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · have := l _ f
    rw [Nat.mul_succ] at this
    omega
  · have := v _ f
    rw [Nat.succ_mul]
    omega

#print axioms relayCosts
end Arms
end Envelope
