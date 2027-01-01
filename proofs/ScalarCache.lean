import ScalarGlobal
namespace Envelope
namespace Scalar
open Copies Cells SignedFace Pricing
variable {m a i j k n x : Nat} {w : Word}

theorem pair (a : Nat) (h : privateID m i) : Best (data m a) [0,i] i 2 := by
  obtain ⟨p,q⟩ := h
  have g := Nat.ne_of_gt p
  constructor
  · apply sum.mpr
    simp [avail,domain,privateID,p,q,amount,zeros,rest,g,A,B]
    grind
  intro j n t
  obtain ⟨v,e⟩ := sum.mp t
  have y := (v i (by simp)).2
  simp [amount,rest,zeros,g] at e
  unfold Before A B privateID at *
  grind

theorem pairAll (a : Nat) (h : privateID m i) :
    UsesAll (domain m) (data m a) i [0,i] := by
  obtain ⟨p,q⟩ := h
  refine ⟨by simp [Over,domain];omega,⟨by simp,_,pair a ⟨p,q⟩⟩,fun x t => ?_⟩
  obtain ⟨_,⟨_,d⟩,_⟩ := reached t
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  unfold A B at d
  omega

def one (i : Nat) := Seed.mk i [0,i] 2
def saved (m : Nat) :=
  Seed.mk (A m) (full m (m+2)) (2*(m+1)) ::
  Seed.mk (B m) (full m 1) 2 :: (PrivateQuery.labels m).map one

theorem cache (a : Nat) (l : 0<m) : Book (domain m) (data m a) (saved m) := by
  constructor
  · intro e t
    simp only [saved,List.mem_cons,List.mem_map] at t
    rcases t with rfl|rfl|⟨i,y,rfl⟩
    · exact ⟨allInputs (by omega) (fullA m a),fullA m a⟩
    · exact ⟨allInputs (by decide) (fullB m a l),fullB m a l⟩
    exact ⟨pairAll a (PrivateQuery.listed.mp y),pair a (PrivateQuery.listed.mp y)⟩
  intro x i u
  obtain ⟨_,⟨_,q⟩,_⟩ := reached u
  rcases q with rfl|rfl|⟨v,_⟩
  · exact ⟨_,List.mem_cons_self,rfl⟩
  · exact ⟨_,List.mem_cons_of_mem _ List.mem_cons_self,rfl⟩
  exact ⟨one i,List.mem_cons_of_mem _ (List.mem_cons_of_mem _
    (List.mem_map.mpr ⟨i,PrivateQuery.listed.mpr v,rfl⟩)),rfl⟩

theorem owners (m : Nat) :
    (retained (saved m) [0]).map Seed.label = A m :: B m :: PrivateQuery.labels m := by
  have z : retained (saved m) [0] = saved m := by
    apply List.filter_eq_self.mpr
    intro e h
    simp only [saved,List.mem_cons,List.mem_map] at h
    rcases h with rfl|rfl|⟨i,w,rfl⟩
    · simp [member (show 0 < m+2 by omega),domain]
    · simp [member (show 0 < 1 by decide),domain]
    simp [one]
  rw [z]
  simp [saved,List.map_map,Function.comp_def,one]

theorem distinct (m : Nat) :
    ((retained (saved m) [0]).map Seed.label).Nodup ∧
    (retained (saved m) [0]).length = m+2 := by
  constructor
  · rw [owners,List.nodup_cons,List.nodup_cons]
    have t : (PrivateQuery.labels m).Nodup := List.nodup_range'
    simp [t,A,B,PrivateQuery.listed]
  simpa [PrivateQuery.labels] using congrArg List.length (owners m)

#print axioms cache
#print axioms distinct
end Scalar
end Envelope
