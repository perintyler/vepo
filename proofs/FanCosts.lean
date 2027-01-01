import StarInputs
namespace Envelope
namespace Arms
variable {B j r d x c n : Nat}

theorem spoke (b : 2 < B) (p : 0 < j) (m : x ∈ ports B j r) (a : c ≤ 2) :
    Path (fan B j r) (arms d) x c n ↔
    (c=0 ∧ n=j+1) ∨ (c=1 ∧ n=1) ∨ (c=2 ∧ (n=d+1 ∨ n=j+1+d)) := by
  simp [ports,List.mem_range'] at m
  obtain ⟨i,l,e⟩ := m
  rw [branch (fanSep b) ⟨by omega,by omega⟩]
  have ps : (fan B j r).parents x = [B+(j-1),1] := by
    simp [fan,show x ≠ B+j+r by omega,show B+j ≤ x by omega]
  have t : tips 1 := by unfold tips;omega
  rw [ps]
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  constructor
  · rintro (u|⟨_,rfl|rfl,k,z,w⟩)
    · omega
    · have := (trunk b (by omega : j-1 < j) a).mp z
      omega
    · have := (fromOld (fanSep b) t).mp z
      unfold arms at this
      omega
  · intro h
    by_cases l : c=1 ∨ (c=2 ∧ n=d+1)
    · exact .inr ⟨1,.inr rfl,n-1,.old ⟨t,by omega⟩,by omega⟩
    exact .inr ⟨_,.inl rfl,n-1,(trunk b (by omega : j-1<j) a).mpr (by omega),by omega⟩

theorem constantCost {H : Row} {k : Nat} {w : Word}
    (h : ∀ x ∈ w, H x c k ∧ ∀ i, H x c i → k ≤ i) :
    Sum H w c (w.length*k) ∧ ∀ n, Sum H w c n → w.length*k ≤ n := by
  induction w with
  | nil => simp [Sum]
  | cons x w ih =>
    obtain ⟨t,q⟩ := h x (by simp)
    obtain ⟨u,v⟩ := ih (fun y m => h y (List.mem_cons_of_mem _ m))
    rw [List.length_cons,Nat.succ_mul,Nat.add_comm]
    refine ⟨⟨k,_,t,u,rfl⟩,?_⟩
    rintro _ ⟨i,a,p,s,rfl⟩
    exact Nat.add_le_add (q i p) (v a s)

theorem fanCosts (b : 2 < B) (p : 0 < j) (g : 0 < r) (d : Nat) :
    let H := Path (fan B j r) (arms d)
    Sum H (stars B j r) 0 (r+1+r*j) ∧ Sum H (stars B j r) 2 ((r+1)*(d+1)) ∧
    ∀ i m, Sum H (stars B j r) i m →
      (i=0 ∧ r+1+r*j ≤ m) ∨ (i=2 ∧ (r+1)*(d+1) ≤ m) := by
  let H := Path (fan B j r) (arms d)
  have left : ∀ x ∈ ports B j r, H x 0 (j+1) ∧ ∀ i, H x 0 i → j+1 ≤ i := by
    intro x h
    refine ⟨(spoke b p h (by decide)).mpr (by omega),fun i a => ?_⟩
    have := (spoke b p h (by decide)).mp a
    omega
  have right : ∀ x ∈ ports B j r, H x 2 (d+1) ∧ ∀ i, H x 2 i → d+1 ≤ i := by
    intro x h
    refine ⟨(spoke b p h (by decide)).mpr (by omega),fun i a => ?_⟩
    have := (spoke b p h (by decide)).mp a
    omega
  obtain ⟨s,l⟩ := constantCost left
  obtain ⟨t,u⟩ := constantCost right
  have len : (ports B j r).length=r := by simp [ports]
  rw [len] at s l t u
  have a : (fan B j r).fresh (B+j+r) := ⟨by omega,by omega⟩
  have m : 0 ∈ (fan B j r).parents (B+j+r) := by simp [fan]
  have v : tips 0 := by unfold tips;omega
  refine ⟨⟨1,_,.step a m (.old ⟨v,.inl ⟨rfl,rfl⟩⟩),s,by rw [Nat.mul_succ];omega⟩,
    ⟨d+1,_,.step a m (.old ⟨v,.inr ⟨rfl,rfl⟩⟩),t,by rw [Nat.succ_mul];omega⟩,?_⟩
  intro i k h
  have out := offWord (fanFree b p) (by simp [stars,ports];omega) h
  obtain ⟨y,z,e,f,rfl⟩ := h
  rcases (branch (fanSep b) a).mp e with h|⟨q,w,k,vv,eq⟩
  · exact False.elim (out (by simp [stars,h.1]))
  simp [fan] at w
  subst q
  have := (fromOld (fanSep b) v).mp vv
  rcases this.2 with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · have := l _ f
    rw [Nat.mul_succ] at this
    omega
  · have := u _ f
    rw [Nat.succ_mul]
    omega

#print axioms fanCosts
end Arms
end Envelope
