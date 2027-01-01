import JointReplay
namespace Envelope
namespace JointCost
open QueryDAG Shared
variable {m a b i k : Nat} {R D : Type}
variable (p : Policy m R D)

def one (m k : Nat) (s : Status Nat) : Policy m Unit Nat where
  req _ x := Scalar.privateID m x ∧ x≤k
  privateOnly _ _ h := h.1
  schedule _ := s

theorem oneColumn (t : k≤m) (x : Nat) :
    Mention (one m k .ready) x ↔ Scalar.privateID k x := by
  simp [Mention,Column,one,Scalar.privateID]
  omega

theorem onePrice (t : k≤m) : price (one m k .ready)=(k+1)/2 := by
  have u (x) : x ∈ unionList (one m k .ready) ↔ x ∈ PrivateQuery.labels k := by
    rw [listed,oneColumn t,PrivateQuery.listed];rfl
  have r : (unionList (one m k .ready)).Nodup :=
    List.Nodup.sublist List.filter_sublist List.nodup_range'
  have y : (PrivateQuery.labels k).Nodup := List.nodup_range'
  have z := Nat.le_antisymm (r.length_le_of_subset (fun _ => (u _).mp))
    (y.length_le_of_subset (fun _ => (u _).mpr))
  rw [price,z,PrivateQuery.labels,List.length_range']

theorem twoCodes (l : 0<k) (t : k≤m) :
    keyAt (one m k .ready) 1 ≠ keyAt (one m k .ready) 0 ∧
    ∀ a, keyAt (one m k .ready) a = keyAt (one m k .ready) 0 ∨
      keyAt (one m k .ready) a = keyAt (one m k .ready) 1 := by
  refine ⟨(difference _ _).mpr ((oneColumn t 1).mpr ⟨by decide,l⟩),fun a => ?_⟩
  by_cases e : Mention (one m k .ready) a
  · right
    rw [classified]
    funext r
    obtain ⟨_,h⟩ := e
    obtain ⟨_,g⟩ := (oneColumn t 1).mpr ⟨by decide,l⟩
    exact propext ⟨fun _ => g,fun _ => h⟩
  exact .inl (Classical.byContradiction fun h => e ((difference _ _).mp h))

theorem failedFree (m k d : Nat) : price (one m k (.failed d))=0 := by
  have y : unionList (one m k (.failed d))=[] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    simp [listed,Mention,Column,one]
  rw [price,y]
  rfl

theorem diagnostics (m k a d e : Nat) (h : d≠e) :
    keyAt (one m k (.failed d)) a ≠ keyAt (one m k (.failed e)) a := by
  intro z
  have t : Status.failed d = Status.failed e := congrFun (congrArg Prod.fst z) ()
  exact h (Status.failed.inj t)

#print axioms onePrice
#print axioms twoCodes
#print axioms failedFree
#print axioms diagnostics
end JointCost
end Envelope
