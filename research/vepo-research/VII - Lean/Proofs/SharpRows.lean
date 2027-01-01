import CopyCeiling
namespace Envelope
namespace Copies

def sparse (L D : Nat) : Row := fun x c n =>
  2 ≤ x ∧ (c=x ∧ n=0 ∨ c=0 ∧ n=(if x=2 then L+1 else L) ∨
    c=1 ∧ n=(if x=2 then L else D))

def sample (m : Nat) : Word := 2 :: List.range' 3 m

variable {L D m x c : Nat}

theorem sampleMem (a : x ∈ sample m) : 2 ≤ x := by
  simp [sample,List.mem_range'] at a
  rcases a with h|⟨_,_,_⟩ <;> omega

theorem sparseUnit (l : 0 < L) (u : L < D) : UnitRows (fun x => 2 ≤ x) (sparse L D) := by
  refine ⟨fun _ a => ⟨a,.inl ⟨rfl,rfl⟩⟩,?_⟩
  intro y c t
  unfold sparse at t
  by_cases h : y=2 <;> simp [h] at t <;> omega

theorem sampleFree (m L D : Nat) : Arms.Free (sparse L D) (sample m) := by
  refine ⟨List.nodup_cons.mpr ⟨by simp [List.mem_range'];intros;omega,List.nodup_range' 1⟩,?_⟩
  rintro y a x _ ne ⟨n,h⟩
  have := sampleMem a
  unfold sparse at h
  omega

theorem twoCommon (h : 0 < m) :
    Common (sparse L D) (sample m) c ↔ c=0 ∨ c=1 := by
  constructor
  · intro t
    obtain ⟨_,a⟩ := t 2 (by simp [sample])
    obtain ⟨_,b⟩ := t 3 (List.mem_cons_of_mem _ (List.mem_range'.mpr ⟨0,h,rfl⟩))
    unfold sparse at a b
    omega
  rintro (rfl|rfl) x a
  · exact ⟨_,sampleMem a,.inr (.inl ⟨rfl,rfl⟩)⟩
  exact ⟨_,sampleMem a,.inr (.inr ⟨rfl,rfl⟩)⟩

theorem sparseDist (g : 2 ≤ x) :
    dist (sparse L D) x 0 = (if x=2 then L+1 else L) ∧
    dist (sparse L D) x 1 = (if x=2 then L else D) := by
  have a : Reach (sparse L D) x 0 := ⟨_,g,.inr (.inl ⟨rfl,rfl⟩)⟩
  have b : Reach (sparse L D) x 1 := ⟨_,g,.inr (.inr ⟨rfl,rfl⟩)⟩
  have y := (shortest a).1
  have z := (shortest b).1
  unfold sparse at y z ⊢
  omega

theorem flat {H : Row} {w : Word} {u : Nat} (a : ∀ x ∈ w, dist H x c = u) :
    cost H w c = w.length*u := by
  induction w with
  | nil => simp [cost]
  | cons x w ih =>
    have t := ih (fun _ m => a _ (List.mem_cons_of_mem _ m))
    rw [List.length_cons,Nat.succ_mul]
    simp only [cost,List.map_cons,List.sum_cons] at t ⊢
    rw [a x (by simp),t,Nat.add_comm]

theorem sparseTotals (L D m : Nat) :
    cost (sparse L D) (sample m) 0 = L+1+m*L ∧
    cost (sparse L D) (sample m) 1 = L+m*D := by
  have q : ∀ x ∈ List.range' 3 m, 3 ≤ x := by
    intro x h
    obtain ⟨_,_,_⟩ := List.mem_range'.mp h
    omega
  have left : cost (sparse L D) (List.range' 3 m) 0 = m*L := by
    rw [flat (u:=L) (by
      intro x h
      have := q x h
      rw [(sparseDist (by omega : 2 ≤ x)).1,ite_eq_right (by omega)])]
    simp
  have right : cost (sparse L D) (List.range' 3 m) 1 = m*D := by
    rw [flat (u:=D) (by
      intro x h
      have := q x h
      rw [(sparseDist (by omega : 2 ≤ x)).2,ite_eq_right (by omega)])]
    simp
  simp only [sample,cost,List.map_cons,List.sum_cons] at left right ⊢
  rw [left,right,(sparseDist (Nat.le_refl 2)).1,(sparseDist (Nat.le_refl 2)).2]
  simp

#print axioms sparseTotals
end Copies
end Envelope
