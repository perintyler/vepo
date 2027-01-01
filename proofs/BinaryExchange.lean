import BinaryReply
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}

open QueryDAG

theorem permission {e : Seed} (g : e ∈ Scalar.saved m) (h : Scalar.avail m x e.label) :
    x ∈ e.input := by
  simp only [Scalar.saved,List.mem_cons,List.mem_map] at g
  rcases g with rfl|rfl|⟨i,y,rfl⟩
  · exact (Scalar.member (by omega)).mpr h.1
  · exact (Scalar.member (by decide)).mpr h.1
  have := PrivateQuery.listed.mp y
  simp only [Scalar.one,Scalar.avail,Scalar.A,Scalar.B] at h
  simp [Scalar.one]
  omega

theorem balanced {e : Seed} (g : e ∈ Scalar.saved m) (b : Scalar.privateID m j)
    (h : ∀ x ∈ e.input, Scalar.avail m x j) :
    Scalar.zeros e.input = Scalar.rest e.input := by
  have t (k) (f : ∀ x ∈ Scalar.full m k, Scalar.avail m x j) : False := by
    have v := (f (m+1) (List.mem_append_right _ (PrivateQuery.listed.mpr (by omega)))).2
    unfold Scalar.A Scalar.B Scalar.privateID at *
    omega
  simp only [Scalar.saved,List.mem_cons,List.mem_map] at g
  rcases g with rfl|rfl|⟨i,y,rfl⟩
  · exact (t _ h).elim
  · exact (t _ h).elim
  simp [Scalar.one,Scalar.zeros,Scalar.rest,Nat.ne_of_gt (PrivateQuery.listed.mp y).1]

theorem exchange {e : Seed} (g : e ∈ Scalar.saved m) (o : Over (Scalar.domain m) e.input) :
    Sum (data m a) (expand m e.input) (sink m j) n ↔
    (∀ x ∈ e.input, Scalar.avail m x j) ∧
    n=(expand m e.input).length + Scalar.amount m 0 e.input j := by
  obtain ⟨l,r⟩ := expanded o
  have z : (∀ x ∈ expand m e.input, sees m x j) ↔
      ∀ x ∈ e.input, Scalar.avail m x j := by
    constructor
    · intro y x p
      rw [← (same (o _ p)).1]
      exact (y _ (List.mem_append_left _ p)).2
    intro y x p
    have u : source m x ∈ QueryDAG.project m (expand m e.input) := List.mem_map_of_mem p
    rw [r,List.mem_append] at u
    exact ⟨l _ p,y _ (u.elim id id)⟩
  rw [sum l,z]
  apply and_congr_right
  intro h
  have y := (h 0 (hasZero g)).2
  have p := balanced g (j:=j)
  have u : Scalar.privateID m j → Scalar.zeros e.input = Scalar.rest e.input := fun c => p c h
  simp only [amount,right,Scalar.amount,r,Scalar.zeros,Scalar.rest,List.count_append,
    List.filter_append,List.length_append] at *
  unfold Scalar.privateID Scalar.A Scalar.B at *
  grind

#print axioms exchange
end BinaryQuery
end Envelope
