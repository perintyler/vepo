import RookPay
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

variable {xs ys : List Nat}

def heavy (M n : Nat) (bs : List Probe) :=
  (List.range M).filter fun i => decide (2≤(pay M n bs).count i)

def light (M n : Nat) (bs : List Probe) :=
  (List.range M).filter fun i => decide ((pay M n bs).count i=1)

def active (M n : Nat) (bs : List Probe) := ∀ i<M, 0<(pay M n bs).count i

theorem heavyMem : i∈heavy M n bs ↔ i<M ∧ 2≤(pay M n bs).count i := by simp [heavy]
theorem lightMem : i∈light M n bs ↔ i<M ∧ (pay M n bs).count i=1 := by simp [light]

theorem inject (r : Nat → Nat → Prop) (a : xs.Nodup)
    (b : ∀ i∈xs, ∃ j∈ys, r i j)
    (d : ∀ i∈xs, ∀ k∈xs, ∀ j∈ys, r i j → r k j → i=k) :
    xs.length≤ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨j,m,v⟩ := b x (by simp)
    obtain ⟨o,f⟩ := List.nodup_cons.mp a
    have h : ∀ i∈xs, ∃ l∈ys.erase j, r i l := by
      intro i p
      obtain ⟨l,k,e⟩ := b i (by simp [p])
      have u : l≠j := by
        rintro rfl
        exact o ((d i (by simp [p]) x (by simp) l k e v) ▸ p)
      exact ⟨l,(List.mem_erase_of_ne u).mpr k,e⟩
    have t := ih f h (fun i p l k j a => d i (by simp [p]) l (by simp [k]) j (List.erase_subset a))
    rw [List.length_erase_of_mem m] at t
    have := List.length_pos_of_mem m
    rw [List.length_cons]
    omega

theorem charge (a : xs.Nodup) (b : ∀ i∈xs, 0<ys.count i) :
    xs.length+(xs.filter (fun i => decide (2≤ys.count i))).length≤ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨n,g⟩ := List.nodup_cons.mp a
    have c := b x (by simp)
    have d (i) (m : i∈xs) : (ys.erase x).count i=ys.count i :=
      List.count_erase_of_ne (by rintro rfl;contradiction)
    have z := ih (ys:=ys.erase x) g (fun i m => by rw [d i m];exact b i (by simp [m]))
    have k : (xs.filter fun i => decide (2≤(ys.erase x).count i))=
        xs.filter fun i => decide (2≤ys.count i) :=
      List.filter_congr fun i m => by rw [d i m]
    rw [k,List.length_erase_of_mem (List.count_pos_iff.mp c)] at z
    have s := List.count_le_length (a:=x) (l:=ys)
    by_cases p : 2≤ys.count x
    · have v : x∈ys.erase x := List.count_pos_iff.mp (by rw [List.count_erase_self];omega)
      have j := ih (ys:=(ys.erase x).erase x) g (fun i m => by
        rw [List.count_erase_of_ne (show i≠x by rintro rfl;contradiction),d i m]
        exact b i (by simp [m]))
      have t : (xs.filter fun i => decide (2≤((ys.erase x).erase x).count i))=
          xs.filter fun i => decide (2≤ys.count i) :=
        List.filter_congr fun i m => by
          rw [List.count_erase_of_ne (show i≠x by rintro rfl;contradiction),d i m]
      rw [t,List.length_erase_of_mem v,List.length_erase_of_mem (List.count_pos_iff.mp c)] at j
      simp [p];omega
    simp [p];omega

theorem activeBound (a : active M n bs) :
    M+(heavy M n bs).length≤(pay M n bs).length ∧
    M≤(heavy M n bs).length+(light M n bs).length := by
  have f := charge (xs:=List.range M) (ys:=pay M n bs) List.nodup_range
    (fun i m => a i (List.mem_range.mp m))
  rw [List.length_range] at f
  refine ⟨f,?_⟩
  rw [← List.length_append]
  apply Nat.le_trans (Nat.le_of_eq (List.length_range (n:=M)).symm)
  apply List.Nodup.length_le_of_subset List.nodup_range
  intro i m
  have l := List.mem_range.mp m
  have := a i l
  rw [List.mem_append,heavyMem,lightMem]
  omega

#print axioms activeBound
end Rook
