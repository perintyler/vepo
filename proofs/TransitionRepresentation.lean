import TransitionEmbed
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

open BinaryMenu

def menuSide (T : Nat) (xs ys : List Word) :=
  xs.length=T ∧ ys.length=T ∧ Bounded xs 4 ∧ Bounded ys 4 ∧
    (∃ x, xs.count x=4 ∧ ys.count x=4) ∧
    (∀ x, x∈xs ↔ x∈ys) ∧ occupancy xs 2=occupancy ys 2

theorem mapped {f : Nat → Word} (a : Embeds f) (h : side T us vs) :
    menuSide T (us.map f) (vs.map f) := by
  obtain ⟨l,r,p,q,m,y,e,c⟩ := h
  have j (l : List Nat) : (l.map f).count (f 0)=l.count 0 := by
    induction l with
    | nil => rfl
    | cons x l ih =>
      rw [List.map_cons,List.count_cons,List.count_cons (l:=l)]
      simp only [beq_iff_eq,a x 0,ih]
  refine ⟨by simpa,by simpa,limit a p,limit a q,⟨f 0,by rwa [j],by rwa [j]⟩,?_,?_⟩
  · intro z;simp [e]
  rw [transfer a,transfer a,Rare.second,Rare.second,c,l,r]

theorem words (us vs : List Nat) : ∃ W, (∀ x∈us, x≤W) ∧ ∀ x∈vs, x≤W := by
  have p : ∀ xs : List Nat, ∃ W, ∀ x∈xs, x≤W := by
    intro xs
    induction xs with
    | nil => exact ⟨0,by simp⟩
    | cons x xs ih =>
      obtain ⟨W,h⟩ := ih
      exact ⟨W+x,List.forall_mem_cons.mpr ⟨by omega,fun y l => by have := h y l;omega⟩⟩
  obtain ⟨W,h⟩ := p (us++vs)
  exact ⟨_,fun _ m => h _ (List.mem_append_left _ m),fun _ m => h _ (List.mem_append_right _ m)⟩

theorem representationPair (h : side T us vs) :
    ∃ d, 0<d ∧ ∃ ws zs : List Word, ws.length=T ∧ zs.length=T ∧ Long ws d ∧ Long zs d ∧
      ∃ f : Nat → Word, Embeds f ∧ run ws (T+d)=us.map f ∧ run zs (T+d)=vs.map f := by
  obtain ⟨W,p,q⟩ := words us vs
  have u := representation p
  have v := representation q
  have j := aligned p 0
  have k := aligned q 0
  rw [h.1] at u j
  rw [h.2.1] at v k
  simp only [Nat.zero_add] at j k
  exact ⟨T+W+1,by omega,_,_,j.1,k.1,j.2,k.2,_,inject T W,u,v⟩

#print axioms representationPair
end Transition
end Marginal
end Occupancy
