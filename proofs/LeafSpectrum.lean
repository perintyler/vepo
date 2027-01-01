import LeafJoint
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

theorem noClip (h : depth p≤n) : clip n p=p := by
  induction p generalizing n with
  | leaf => cases n <;> rfl
  | ask i l r a b =>
    rw [depth] at h
    cases n with
    | zero => omega
    | succ n => rw [clip,a (n:=n) (by omega),b (n:=n) (by omega)]

theorem zeroJoint : Joint (energy [] []) 0 0 1 := by
  have l : Ready (energy [] []) := tiny (energySupport [] []) (by simp)
  have s : Within (energy [] []) [] 0 := l
  refine ⟨⟨⟨[],s,by simpa using exponential s⟩,fun _ _ _ => Nat.zero_le _,
    fun _ _ => Nat.zero_le _⟩,⟨.leaf,l,rfl⟩,?_⟩
  intro q h
  obtain ⟨r,_,_,_,m⟩ := compress h
  have := nodes r
  omega

theorem spectrum (d n k m : Nat) :
    (∃ t ss, (labels ss).length≤m ∧ Joint (energy t ss) d n k) ↔
      d≤n ∧ n<k ∧ k≤2^d ∧ n≤m-2 := by
  constructor
  · rintro ⟨t,ss,u,a⟩
    obtain ⟨e,g,v⟩ := bounds a
    have := labelBound a.1
    exact ⟨e,g,v,by omega⟩
  rintro ⟨e,g,v,c⟩
  by_cases h : n=0
  · have y : d=0 := by omega
    rw [y,Nat.pow_zero] at v
    rw [y,h,show k=1 by omega]
    exact ⟨[],[],Nat.zero_le _,zeroJoint⟩
  obtain ⟨p,b,l,w,u⟩ := prescribe e g v
  have a : queries p⊆List.range m := by
    intro j r
    rw [List.mem_range]
    have := (u j).mp r
    omega
  obtain ⟨t,ss,z,r,y⟩ := model a b (by simp;omega)
  have s := jointLaw a b r y List.nodup_range
  rw [List.length_range,noClip (by omega),l,w,cardLaw u,Nat.min_eq_left (by omega),
    Nat.min_eq_left c] at s
  have i : labels ss⊆List.range m := fun _ h => z (List.mem_eraseDups.mp h)
  exact ⟨_,_,by simpa [labels] using (distinct _).length_le_of_subset i,s⟩

#print axioms spectrum
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
