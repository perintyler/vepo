import LongGraph
namespace Envelope
namespace Binary
open Copies Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word} {i j x n p q d B : Nat}

def limit (d : Nat) := d+d*d/4

theorem splitBound (h : p+q ≤ d) : p+q+p*q ≤ limit d := by
  have e : 4*(p*q) ≤ (p+q)*(p+q) := by
    rcases Nat.le_total p q with a|a
    · obtain ⟨r,rfl⟩ := Nat.exists_eq_add_of_le a
      grind
    obtain ⟨r,rfl⟩ := Nat.exists_eq_add_of_le a
    grind
  have := Nat.mul_le_mul h h
  unfold limit;omega

theorem balanced (d : Nat) : d+(d/2)*(d-d/2) = limit d := by
  have : d=d/2+d/2 ∨ d=d/2+d/2+1 := by omega
  generalize d/2 = p at *
  unfold limit
  rcases this with rfl|rfl
  · rw [show p+p-p=p by omega,show (p+p)*(p+p)=4*(p*p) by grind]
    omega
  rw [show p+p+1-p=p+1 by omega,show (p+p+1)*(p+p+1)=4*(p*(p+1))+1 by grind]
  omega

theorem totalCopies (s : Word) (p x : Nat) :
    (copies s p).length = p*s.length ∧ (copies s p).count x = p*s.count x ∧
    copies s p ⊆ s := by
  induction p with
  | zero => simp [copies]
  | succ p ih =>
    rw [copies,List.length_append,List.count_append,ih.1,ih.2.1,Nat.succ_mul,Nat.succ_mul]
    exact ⟨Nat.add_comm ..,Nat.add_comm ..,List.append_subset.mpr ⟨fun _ m => m,ih.2.2⟩⟩

noncomputable def low (H : Row) (i : Nat) (s : Word) :=
  s.filter (fun x => dist H x i = 1)

theorem lowMem : x ∈ low H i s ↔ x ∈ s ∧ dist H x i = 1 := by simp [low]

theorem atOne (a : ∀ x ∈ s, dist H x i = 1) : cost H s i = s.length := by
  induction s with
  | nil => rfl
  | cons x s ih =>
    change dist H x i + cost H s i = s.length+1
    rw [a _ (by simp),ih (fun _ m => a _ (List.mem_cons_of_mem _ m)),Nat.add_comm]

theorem profile (a : ∀ x ∈ s, dist H x i ≤ 2) :
    cost H s i + (low H i s).length ≤ 2*s.length := by
  induction s with
  | nil => exact Nat.le_refl _
  | cons x s ih =>
    have f := a x (by simp)
    have h := ih (fun _ m => a _ (List.mem_cons_of_mem _ m))
    change dist H x i + cost H s i + _ ≤ 2*(s.length+1)
    unfold low at *
    rw [List.filter_cons]
    split <;> simp_all only [decide_eq_true_eq,List.length_cons] <;> omega

theorem penaltyAt (a : ∀ y ∈ v, 1 ≤ dist G y j) (e : 2 ≤ dist G x j) :
    v.length+v.count x ≤ cost G v j := by
  induction v with
  | nil => exact Nat.le_refl _
  | cons y v ih =>
    have f := a y (by simp)
    have h := ih (fun _ m => a _ (List.mem_cons_of_mem _ m))
    change v.length+1+_ ≤ dist G y j + cost G v j
    simp only [List.count_cons,beq_iff_eq]
    split <;> grind

theorem pack (u : ∀ x ∈ s, dist H x i ≤ 2) (b : s.length ≤ d) :
    ∃ v : Word, s ⊆ v ∧ v ⊆ s ∧ s.length ≤ v.length ∧ v.length ≤ limit d ∧
      ∀ x ∈ s, dist H x i = 1 → cost H v i < v.length + v.count x := by
  let a := low H i s
  let p := s.length-a.length
  have t : a.length ≤ s.length := List.length_filter_le ..
  have z : p+a.length=s.length := by unfold p;omega
  have h := totalCopies a p 0
  refine ⟨s++copies a p,fun _ m => List.mem_append_left _ m,
    List.append_subset.mpr ⟨fun _ m => m,fun _ m => (lowMem.mp (h.2.2 m)).1⟩,by simp,?_,?_⟩
  · rw [List.length_append,h.1]
    have := splitBound (p:=p) (q:=a.length) (by omega : p+a.length≤d)
    omega
  intro x m e
  have t₁ : 1 ≤ s.count x := List.count_pos_iff.mpr m
  have t₂ : 1 ≤ a.count x := List.count_pos_iff.mpr (lowMem.mpr ⟨m,e⟩)
  have f := Nat.mul_le_mul_left p t₂
  have g : cost H s i + a.length ≤ 2*s.length := profile u
  rw [added,Competition.price,atOne (s:=a) (i:=i) (H:=H) (fun _ y => (lowMem.mp y).2),
    List.length_append,h.1,List.count_append,(totalCopies a p x).2.1]
  omega

#print axioms pack

end Binary
end Envelope
