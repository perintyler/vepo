import SplitMatch
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

def pairs (d : Nat) : List Word :=
  ((List.range (d+1)).flatMap fun a =>
    ((List.range (d+1)).filter fun b =>
      decide (0<a ∧ a<b ∧ a+b≤d ∧ Nat.gcd a b=1)).map (word a)).eraseDups

theorem member : w∈pairs d ↔
    ∃ a b, 0<a ∧ a<b ∧ a+b≤d ∧ Nat.gcd a b=1 ∧ word a b=w := by
  rw [pairs,List.mem_eraseDups,List.mem_flatMap]
  simp only [List.mem_map,List.mem_filter,List.mem_range,decide_eq_true_eq]
  constructor
  · rintro ⟨a,_,b,⟨_,p,l,u,g⟩,e⟩
    exact ⟨a,b,p,l,u,g,e⟩
  rintro ⟨a,b,p,l,u,g,e⟩
  exact ⟨a,by omega,b,⟨by omega,p,l,u,g⟩,e⟩

theorem samePair (p : v∈pairs d) (t : w∈pairs d) (h : Matches v w) : v=w := by
  obtain ⟨a,b,l,u,_,g,rfl⟩ := member.mp p
  obtain ⟨x,y,m,n,_,z,rfl⟩ := member.mp t
  obtain ⟨_,r,s⟩ := aligned l (Nat.le_of_lt u) m n h
  have f : x+y=a+b := by
    have q := Nat.gcd_mul_left (x+y) a b
    rw [r,s,Nat.gcd_mul_left,g,z,Nat.mul_one,Nat.mul_one] at q
    exact q.symm
  rw [f] at r s
  have i : 0<a+b := by omega
  rw [Nat.eq_of_mul_eq_mul_left i r,Nat.eq_of_mul_eq_mul_left i s]

theorem uniqueWords (S : List Word) : S.eraseDups.Nodup := by
  cases S with
  | nil => simp
  | cons w S =>
    rw [List.eraseDups_cons,List.nodup_cons]
    exact ⟨by simp,uniqueWords _⟩
termination_by S.length
decreasing_by exact Nat.lt_succ_of_le (List.length_filter_le ..)

theorem essential (d : Nat) : Independent (pairs d) := by
  have e : (pairs d).Nodup := uniqueWords _
  intro w p
  refine ⟨?_,fun v t h => e.not_mem_erase
    (show w∈(pairs d).erase w by rwa [samePair (List.mem_of_mem_erase t) p h] at t)⟩
  obtain ⟨a,b,l,u,_,_,rfl⟩ := member.mp p
  exact both l (by omega)

#print axioms member
#print axioms samePair
#print axioms essential
end HistorySplit
end Envelope
