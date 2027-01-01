import SplitWord
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

variable {f : Nat → Nat}

theorem orientations (m : Mixed v) (t : v.Perm (word a b))
    (l : 0<x) (h : x<y) (r : Ratio (v.map f) (word x y)) :
    (x+y)*a=(a+b)*x ∧ (x+y)*b=(a+b)*y ∨
    (x+y)*b=(a+b)*x ∧ (x+y)*a=(a+b)*y := by
  have q := onto m r
  obtain ⟨s,z⟩ := support (both l (show 0<y by omega)) (fun _ p => onlyTwo p)
  obtain ⟨i,p,e⟩ := List.mem_map.mp (q s)
  obtain ⟨j,u,g⟩ := List.mem_map.mp (q z)
  have a0 := r 0
  have a1 := r 1
  rw [(t.map f).count_eq,List.length_map,t.length_eq,len,len,atZero] at a0
  rw [(t.map f).count_eq,List.length_map,t.length_eq,len,len,atOne] at a1
  rcases onlyTwo (t.subset p) with rfl|rfl <;>
    rcases onlyTwo (t.subset u) with rfl|rfl
  · omega
  · left
    simpa [word,List.map_replicate,e,g,List.count_replicate] using And.intro a0 a1
  · right
    simpa [word,List.map_replicate,e,g,List.count_replicate] using And.intro a0 a1
  omega

theorem straight (p : 0<a) (l : a≤b) (q : 0<x) (h : x<y)
    (m : Mixed v) (t : v.Perm (word a b)) (r : Ratio (v.map f) (word x y)) :
    a<b ∧ (x+y)*a=(a+b)*x ∧ (x+y)*b=(a+b)*y := by
  have z := Nat.mul_lt_mul_of_pos_left h (show 0<a+b by omega)
  have u := Nat.mul_le_mul_left (x+y) l
  rcases orientations m t q h r with ⟨k,e⟩|⟨k,e⟩
  · refine ⟨?_,k,e⟩
    exact Nat.lt_of_not_ge fun d => by have := Nat.mul_le_mul_left (x+y) d;omega
  omega

theorem aligned (p : 0<a) (l : a≤b) (q : 0<x) (h : x<y)
    (j : Matches (word a b) (word x y)) :
    a<b ∧ (x+y)*a=(a+b)*x ∧ (x+y)*b=(a+b)*y := by
  obtain ⟨v,t,m,f,r⟩ := j
  rcases binaryFace t m with s|s
  · exact straight p l q h m s r
  have := (straight (by decide) (Nat.le_refl _) q h m s r).1
  omega

#print axioms orientations
#print axioms straight
#print axioms aligned
end HistorySplit
end Envelope
