import LongRoute
namespace Envelope
namespace Arms

def query (B r : Nat) := 0 :: List.replicate r (B+r)
variable {B r d c n : Nat}

theorem copies (H : Row) {x a : Nat} (p : H x c a) (t : Nat) :
    Sum H (List.replicate t x) c (t*a) := by
  induction t with
  | zero => simp [Sum]
  | succ t ih =>
    rw [List.replicate_succ]
    exact ⟨a,_,p,ih,by rw [Nat.succ_mul,Nat.add_comm]⟩

theorem floorCost (H : Row) {x a t : Nat} (p : ∀ j, H x c j → a ≤ j)
    (s : Sum H (List.replicate t x) c n) : t*a ≤ n := by
  induction t generalizing n with
  | zero => simp
  | succ t ih =>
    rw [List.replicate_succ] at s
    obtain ⟨i,j,l,u,rfl⟩ := s
    rw [Nat.succ_mul,Nat.add_comm]
    exact Nat.add_le_add (p _ l) (ih u)

theorem prices (b : 2 < B) (p : 0 < r) (d : Nat) :
    let H := Path (ramp B r) (arms d)
    Sum H (query B r) 0 (r*(r+1)) ∧ Sum H (query B r) 2 (d+r*(d+1)) ∧
    ∀ i m, Sum H (query B r) i m →
      (i=0 ∧ r*(r+1) ≤ m) ∨ (i=2 ∧ d+r*(d+1) ≤ m) := by
  have t : tips 0 := by unfold tips;omega
  constructor
  · exact ⟨0,_,.old ⟨t,.inl ⟨rfl,rfl⟩⟩,
      copies _ ((top b p (c:=0) (by decide)).mpr (.inl ⟨rfl,rfl⟩)) r,by omega⟩
  constructor
  · exact ⟨d,_,.old ⟨t,.inr ⟨rfl,rfl⟩⟩,
      copies _ ((top b p (c:=2) (by decide)).mpr (.inr (.inr ⟨rfl,.inl rfl⟩))) r,rfl⟩
  rintro i m ⟨a,z,u,v,rfl⟩
  have h := (fromOld (separate b) t).mp u
  rcases h.2 with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · have lo : r*(r+1) ≤ z := floorCost _ (fun j y => by
      have := (top b p (c:=0) (by decide)).mp y
      omega) v
    omega
  · have lo : r*(a+1) ≤ z := floorCost _ (fun j y => by
      have := (top b p (c:=2) (by decide)).mp y
      omega) v
    omega

theorem switch (b : 2 < B) (d : Nat) :
    Picks (Path (ramp B (d+1)) (arms d)) (query B (d+1)) 2 ∧
    Picks (Path (ramp B (d+1)) (arms (d+1))) (query B (d+1)) 0 := by
  obtain ⟨_,s,m⟩ := prices b (r:=d+1) (by omega) d
  obtain ⟨t,_,n⟩ := prices b (r:=d+1) (by omega) (d+1)
  have le : 2 ≤ (query B (d+1)).length := by simp [query]
  have eq : (d+1)*(d+1+1) = (d+1)*(d+1)+(d+1) := Nat.mul_succ _ _
  refine ⟨⟨le,_,s,fun i j l => ?_⟩,le,_,t,fun i j l => ?_⟩
  · have := m i j l
    unfold Before
    omega
  · have := n i j l
    unfold Before
    omega

def Diff (d M : Nat) := ∃ E, Legal tips E ∧ Size E M ∧ Separate tips (arms d) E ∧
  Separate tips (arms (d+1)) E ∧ ∃ w, Over (fun x => tips x ∨ E.fresh x) w ∧
    ¬ Same (Path E (arms d)) (Path E (arms (d+1))) w

theorem threshold (a : 0 < d) (M : Nat) : Diff d M ↔ d+2 ≤ M := by
  constructor
  · rintro ⟨E,l,⟨xs,h,q⟩,s,t,w,_,no⟩
    apply Nat.le_of_not_gt
    intro z
    exact no (blind a (by omega) l s t ⟨xs,by omega,q⟩ ⟨xs,by omega,q⟩)
  · intro h
    obtain ⟨xs,u,q⟩ := size 3 (d+1)
    refine ⟨ramp 3 (d+1),legal _ _,⟨xs,by omega,q⟩,separate (by decide),separate (by decide),
      query 3 (d+1),?_,?_⟩
    · intro x m
      simp [query,List.mem_replicate] at m
      rcases m with rfl|rfl
      · exact .inl (by unfold tips;omega)
      · exact .inr ⟨by omega,by omega⟩
    · intro eq
      obtain ⟨p,_,_,v⟩ := switch (B:=3) (by decide) d
      obtain ⟨_,_,w⟩ := (eq.2.1 2).mp p
      have := (unique v w).1
      omega

#print axioms switch
#print axioms threshold
end Arms
end Envelope
