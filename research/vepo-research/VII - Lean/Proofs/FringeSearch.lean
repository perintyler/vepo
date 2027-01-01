import FringePair
namespace Comparator
namespace Search
namespace Fringe
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

def sides (a b : Nat) : Plan (2^a) (2^b) :=
  .ask (0,lastTest _,()) fun z =>
    if z then both (.stop (Fin.last _)) (bisect _ b 0)
    else both (full a) (.stop (Fin.last _))

def search (a b : Nat) : Plan (2^a) (2^b) :=
  .ask (lastTest _,lastTest _,()) fun z =>
    if z then both (bisect _ a 0) (bisect _ b 0)
    else sides a b

theorem whole (p : 1≤a) (q : 2≤b) :
    solves [2^a,2^b] (search a b) (a+b+1) := by
  intro x
  have d : answer [2^a,2^b] x (lastTest _,lastTest _,())=true ↔
      x.1.val<2^a ∧ x.2.1.val<2^b := by
    simp [answer,lastTest,clip,Nat.min_eq_left (Nat.two_pow_pos _)]
  have f : answer [2^a,2^b] x (0,lastTest _,())=true ↔ x.2.1.val<2^b := by
    simp [answer,lastTest,clip,Nat.min_eq_left (Nat.two_pow_pos _),x.1.isLt]
  rw [search,readout,trace,List.length_cons]
  simp only [d]
  split
  · rename_i h
    have r := parallel (x:=x) (inner h.1) (inner h.2)
    exact ⟨r.1,Nat.succ_le_succ r.2⟩
  rename_i h
  rw [sides,readout,trace,List.length_cons]
  simp only [f]
  split
  · rename_i v
    have r := parallel (x:=x) (outer (fun g => h ⟨g,v⟩)) (inner v)
    exact ⟨r.1,Nat.succ_le_succ (Nat.le_trans (Nat.succ_le_succ r.2) (by omega))⟩
  rename_i v
  have r := parallel (x:=x) (anyValue _) (outer v)
  exact ⟨r.1,Nat.succ_le_succ (Nat.le_trans (Nat.succ_le_succ r.2) (by omega))⟩

theorem price (p : 1≤a) (q : 2≤b) :
    (∃ t, solves [2^a,2^b] t k) ↔ a+b+1≤k := by
  constructor
  · rintro ⟨t,h⟩
    have v := information h
    simp only [volume,Nat.mul_one] at v
    have d : 2^(a+b)<(2^a+1)*(2^b+1) := by
      rw [Nat.pow_add,Nat.succ_mul,Nat.mul_succ]
      have := Nat.two_pow_pos a
      have := Nat.two_pow_pos b
      omega
    exact (Nat.pow_lt_pow_iff_right (by decide : 1<2)).mp (Nat.lt_of_lt_of_le d v)
  intro h
  exact ⟨_,fun x => ⟨(whole p q x).1,Nat.le_trans (whole p q x).2 h⟩⟩

#print axioms price
end Fringe
end Search
end Comparator
