import CutWorlds
namespace CutModel
variable {D U : SetList}

theorem halve (i : Nat) (v : Bits) (n : D.Nodup) (a : i∈D) :
    mass (worlds (i::U)) (Pinned D v)=mass (worlds U) (Pinned (D.erase i) v) := by
  rw [massStep,hit,hit,← n.erase_eq_filter i]
  have h : mass (worlds U) (fun _ => False)=0 := by simp [mass,List.filter_eq_nil_iff]
  cases v i <;> simp [a,h]

theorem double (i : Nat) (v : Bits) (n : D.Nodup) (a : i∉D) :
    mass (worlds (i::U)) (Pinned D v)=mass (worlds U) (Pinned D v)*2 := by
  rw [massStep,hit,hit,← n.erase_eq_filter i,List.erase_of_not_mem a]
  simp [a,Nat.mul_two]

theorem volume (v : Bits) (n : D.Nodup) (s : D ⊆ U) :
    2^D.length * mass (worlds U) (Pinned D v)=2^U.length := by
  induction U generalizing D with
  | nil =>
    have := List.subset_nil.mp s
    subst D
    simp [worlds,Pinned,mass]
  | cons i is ih =>
    rw [List.length_cons,Nat.pow_succ]
    by_cases e : i∈D
    · have h : D.erase i ⊆ is := by
        intro x m
        obtain ⟨a,b⟩ := n.mem_erase_iff.mp m
        exact (List.mem_cons.mp (s b)).resolve_left a
      have z : D.length=(D.erase i).length+1 := by
        have := List.length_pos_of_mem e
        rw [List.length_erase_of_mem e]
        omega
      rw [halve i v n e,z,Nat.pow_succ,Nat.mul_right_comm,ih (n.erase _) h]
    have h : D ⊆ is := by
      intro x m
      rcases List.mem_cons.mp (s m) with rfl|t
      · contradiction
      exact t
    rw [double i v n e,← Nat.mul_assoc,ih n h]

#print axioms volume
end CutModel
