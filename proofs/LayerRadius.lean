import LayerCore
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

theorem middle (p : Short es x y n) (l : y∈sources es) : n≤(core es x).length := by
  obtain ⟨v,t,u,e,_⟩ := vertices p l
  exact e ▸ t.length_le_of_subset u

theorem first (p : Walk es x y (n+1)) : x ∈ sources es := by
  induction n generalizing y with
  | zero =>
    cases p with
    | step u e => cases u; exact List.mem_map.mpr ⟨_,e,rfl⟩
  | succ n ih => cases p with | step u _ => exact ih u

theorem bound (p : Short es x y n) : n≤radius es x := by
  cases n with
  | zero => exact Nat.zero_le _
  | succ n =>
    rw [radius,ite_eq_left (first p.1)]
    by_cases j : y∈sources es
    · exact Nat.le_trans (middle p j) (Nat.le_add_right _ _)
    obtain ⟨z,q,e⟩ := predecessor p
    have s : sink es=true := List.any_eq_true.mpr
      ⟨y,List.mem_map.mpr ⟨(z,y),e,rfl⟩,decide_eq_true j⟩
    rw [ite_eq_left s]
    exact Nat.succ_le_succ (middle q (List.mem_map.mpr ⟨(z,y),e,rfl⟩))

theorem earlier (p : Short es x y n) (u : k≤n) : ∃ z, Short es x z k := by
  induction n generalizing y with
  | zero => exact ⟨y,by rwa [Nat.eq_zero_of_le_zero u]⟩
  | succ n ih =>
    rcases Nat.eq_or_lt_of_le u with rfl|t
    · exact ⟨_,p⟩
    obtain ⟨_,q,_⟩ := predecessor p
    exact ih q (by omega)

#print axioms bound
#print axioms earlier
end WalkLayers
end Envelope
