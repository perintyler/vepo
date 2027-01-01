import SearchHalves
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

def shape (bits : List Nat) := bits.map (fun b => 2^b-1)

def identify : (bits : List Nat) → Tree (Grid (shape bits)) Bool (Grid (shape bits))
  | [] => .stop ()
  | b::bits => descend (m:=2^b-1) (ds:=shape bits) (bisect _ b 0) (identify bits)

theorem success (bs : List Nat) (x : Grid (shape bs)) :
    readout (answer _ x) (identify bs)=x ∧
    (trace (answer _ x) (identify bs)).length=bs.sum ∧
    trace (answer _ x) (identify bs) ⊆ batch (shape bs) := by
  induction bs with
  | nil => cases x;exact ⟨rfl,rfl,fun {_} h => h⟩
  | cons b bs ih =>
    obtain ⟨r,l,h⟩ := ih x.2
    have eq : 0+2^b=2^b-1+1 := by rw [levels,Nat.zero_add]
    obtain ⟨a,d,g⟩ := interval (b:=b) (lo:=0) (m:=2^b-1) x.1 (Nat.le_of_eq eq)
      (Nat.zero_le _) (Nat.lt_of_lt_of_eq x.1.isLt eq.symm)
    obtain ⟨j,w⟩ := descendLaw (ds:=shape bs) (m:=2^b-1) (bisect _ b 0) (identify bs) x
    refine ⟨j.trans (Prod.ext a r),?_,?_⟩
    · change (trace (answer ((2^b-1)::shape bs) x)
        (descend (m:=2^b-1) (ds:=shape bs) (bisect _ b 0) (identify bs))).length=_
      rw [w,List.length_append,List.length_map,List.length_map,d,l,List.sum_cons]
    intro y m
    change y ∈ trace (answer ((2^b-1)::shape bs) x)
      (descend (m:=2^b-1) (ds:=shape bs) (bisect _ b 0) (identify bs)) at m
    rw [w] at m
    change y ∈ batch ((2^b-1)::shape bs)
    rw [batch]
    rcases List.mem_append.mp m with k|k
    · obtain ⟨i,v,rfl⟩ := List.mem_map.mp k
      have ne : i≠0 := by have p := g i v;intro e;rw [e] at p;exact (Nat.lt_irrefl 0) p
      exact List.mem_append_left _ (List.mem_map.mpr
        ⟨i.pred ne,List.mem_finRange _,by rw [Fin.succ_pred]⟩)
    obtain ⟨i,v,rfl⟩ := List.mem_map.mp k
    exact List.mem_append_right _ (List.mem_map.mpr ⟨_,h v,rfl⟩)

theorem power (bs : List Nat) : volume (shape bs)=2^bs.sum := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    change (2^b-1+1)*volume (shape bs)=_
    rw [levels,ih,List.sum_cons,Nat.pow_add]

theorem adaptive (bs : List Nat) (k : Nat) :
    (∃ t, solves (shape bs) t k) ↔ bs.sum≤k := by
  constructor
  · rintro ⟨_,h⟩
    have z := information h
    rw [power] at z
    exact (Nat.pow_le_pow_iff_right (by decide : 1<2)).mp z
  exact fun h => ⟨identify bs,fun x => ⟨(success bs x).1,Nat.le_trans (Nat.le_of_eq (success bs x).2.1) h⟩⟩

#print axioms success
#print axioms adaptive
end Search
end Comparator
