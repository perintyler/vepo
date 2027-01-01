import RewireChain
import Cells
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

def Box (I : Nat → Prop) (E : Nat → Nat → Prop) (B : Nat) :=
  (∀ i, I i → i<B) ∧ ∀ i j, E i j → i<B ∧ j<B
def DAG (E : Nat → Nat → Prop) := ∀ i n, Route E i i n → n=0
def Sub (E F : Nat → Nat → Prop) := ∀ i j, E i j → F i j
def union (E F : Nat → Nat → Prop) := fun i j => E i j ∨ F i j
def Marks (I : Nat → Prop) (E : Nat → Nat → Prop) (i j n : Nat) :=
  Cells.Active I (row I E) i j ∧ Near E i j n

theorem append (s : Route E i j n) (t : Route E j c d) : Route E i c (n+d) := by
  induction s with
  | self => simpa
  | step e _ ih => rw [Nat.succ_add];exact .step e (ih t)

theorem subset (s : Route E i j n) (t : Sub E F) : Route F i j n := by
  induction s with
  | self => exact .self _
  | step e _ ih => exact .step (t _ _ e) ih

theorem inBox (h : Box I E B) (s : Route E i j n) (p : i<B) : j<B := by
  induction s with
  | self => exact p
  | step e _ ih => exact ih (h.2 _ _ e).2

theorem cut (h : Box I E B) : Bound I (row I E) B :=
  ⟨h.1,fun i _ _ p => ⟨p.1,inBox h p.2 (h.1 i p.1)⟩⟩

theorem nearest (s : Route E i j n) : ∃ k, Near E i j k := by
  obtain ⟨k,r,b⟩ := least (p:=Route E i j) ⟨n,s⟩
  exact ⟨k,r,b⟩

theorem boundedMark (h : Box I E B) (t : Marks I E i j n) :
    I i ∧ i<B ∧ j<B := by
  obtain ⟨⟨_,o,_,p⟩,r⟩ := t
  have v := o _ p
  exact ⟨v,h.1 _ v,inBox h r.1 (h.1 _ v)⟩

theorem finiteBound (P : Nat → Nat → Nat → Prop)
    (unique : ∀ x y i j, P x y i → P x y j → i=j) (B : Nat) :
    ∃ L, ∀ i<B, ∀ j<B, ∀ n, P i j n → n≤L := by
  classical
  let size i j := if h : ∃ n, P i j n then h.choose else 0
  let cols i := (List.range B).map (size i)
  let all := (List.range B).flatMap cols
  refine ⟨(0::all).max (by simp),fun i a j b n p => List.le_max_of_mem ?_⟩
  have v : ∃ k, P i j k := ⟨n,p⟩
  have e : size i j=n := by
    simp only [size,dite_eq_left v]
    exact unique _ _ _ _ v.choose_spec p
  exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr ⟨i,List.mem_range.mpr a,
    List.mem_map.mpr ⟨j,List.mem_range.mpr b,e⟩⟩)

#print axioms finiteBound
end Rewire
end Envelope
