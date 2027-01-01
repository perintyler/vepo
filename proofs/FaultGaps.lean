import FaultQueue
namespace Envelope
namespace HistoryFault
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {f e : Nat} {r : X → Bool} {alt : Word → X → Bool} {A : ReplyCost.Tree X} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryBasis ReplyCost

theorem totalLength (h : ∀ w, S.count w≤T.count w) : S.length≤T.length := by
  induction S generalizing T with
  | nil => simp
  | cons x S ih =>
    have l := h x
    rw [List.count_cons_self] at l
    have p : x∈T := List.count_pos_iff.mp (by omega)
    have d : S.length≤(T.erase x).length := by
      apply ih
      intro w
      by_cases t : w=x
      · rw [t,List.count_erase_self];omega
      rw [List.count_erase_of_ne t]
      exact Nat.le_trans List.count_le_count_cons (h w)
    rw [List.length_erase_of_mem p] at d
    have : 0<T.length := List.length_pos_of_mem p
    rw [List.length_cons]
    omega

variable {qs : List X}

theorem tagged (p : w∈S) :
    gaps (bit test (listed S)) (bit test (listed (S.erase w))) qs ≤
      (qs.map (tag test S)).count w := by
  induction qs with
  | nil => simp [gaps]
  | cons q qs ih =>
    rw [List.map_cons,List.count_cons]
    unfold gaps at *
    rw [List.countP_cons]
    by_cases z : bit test (listed S) q=bit test (listed (S.erase w)) q
    · apply Nat.add_le_add ih
      simp [z]
    have lab := label (test:=test) (S:=S) (q:=q) ⟨p,fun h=> z (congrArg Bool.not h)⟩
    apply Nat.add_le_add ih
    simp [lab,z]

theorem fixedLower (b : Basis P S) (t : Robust test P A f e n) (l : Fixed A qs) :
    fixedPrice S.length f e≤n := by
  obtain ⟨u,v,_⟩ := adversaries b t
  have r : (queue S (2*f+e)).length ≤ (qs.map (tag test S)).length := by
    apply totalLength
    intro w
    by_cases y : w∈queue S (2*f+e)
    · obtain ⟨p,c⟩ := repeated (distinct b) y
      rw [c,Nat.two_mul]
      exact Nat.le_trans (gapsLaw l u (v w p)) (tagged p)
    rw [List.count_eq_zero_of_not_mem y]
    omega
  rw [extent,List.length_map] at r
  exact Nat.le_trans r (limit l u)

#print axioms totalLength
#print axioms tagged
#print axioms fixedLower
end HistoryFault
end Envelope
