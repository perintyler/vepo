import SearchCopies
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

open Literal

def weight : (bs : List Nat) → Grid (shape bs) → Nat
  | [],_ => 0
  | b::bs,y => (encode b y.1.val).count true + weight bs y.2

theorem weightZero (bs : List Nat) : weight bs (origin (shape bs))=0 := by
  have f (b : Nat) : (encode b 0).count true=0 := by
    induction b with
    | zero => rfl
    | succ b ih => simp [encode,Nat.not_le_of_gt (Nat.two_pow_pos b),ih]
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    change (encode b 0).count true + weight bs (origin (shape bs))=0
    rw [f,ih]

theorem axisWeight (bs : List Nat) (k : Nat) :
    (∀ y∈batch (shape bs), weight bs y≤k) ↔ ∀ b∈bs, b≤k := by
  induction bs with
  | nil => exact ⟨fun _ _ p => False.elim (List.not_mem_nil p),fun _ _ _ => Nat.zero_le _⟩
  | cons b bs ih =>
    have z : (encode b 0).count true=0 := by
      have p := weightZero [b]
      exact Nat.eq_zero_of_add_eq_zero_right p
    change (∀ y∈batch ((2^b-1)::shape bs), weight (b::bs) y≤k) ↔ _
    rw [batch]
    constructor
    · intro h i m
      rcases List.mem_cons.mp m with eq|g
      · subst i
        by_cases a : 0<b
        · have p : 1<2^b := by
            have u := (Nat.pow_le_pow_iff_right (by decide : 1<2) (m:=b) (n:=1)).mpr a
            exact u
          let v : Fin (2^b-1) := ⟨2^b-2,by omega⟩
          have d := h (v.succ,origin (shape bs)) (List.mem_append_left _
            (List.mem_map.mpr ⟨v,List.mem_finRange _,rfl⟩))
          have u : v.succ.val=2^b-1 := by simp [v];omega
          simp only [weight,u,fullBits,List.count_replicate_self,weightZero,Nat.add_zero] at d
          exact d
        omega
      apply ih.mp _ i g
      intro y l
      have d := h (0,y) (List.mem_append_right _ (List.mem_map.mpr ⟨y,l,rfl⟩))
      change (encode b 0).count true+weight bs y≤k at d
      omega
    intro h y m
    rcases List.mem_append.mp m with a|a
    · obtain ⟨u,_,rfl⟩ := List.mem_map.mp a
      have d := List.count_le_length (a:=true) (l:=encode b u.succ.val)
      rw [sizeEncode] at d
      change (encode b u.succ.val).count true + weight bs (origin (shape bs))≤k
      rw [weightZero,Nat.add_zero]
      exact Nat.le_trans d (h _ (by simp))
    obtain ⟨u,l,rfl⟩ := List.mem_map.mp a
    change (encode b 0).count true + weight bs u≤k
    rw [z,Nat.zero_add]
    exact ih.mpr (fun i p => h i (by simp [p])) u l

#print axioms axisWeight
end Search
end Comparator
