import GraphQuery
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

def Mixed (w : Word) := ∃ x ∈ w, ∃ y ∈ w, x≠y
def project (m : Nat) (w : Word) := w.map (source m)

theorem translated (o : Over (vis m) w) : Over (Scalar.domain m) (project m w) := by
  intro i h
  obtain ⟨x,g,rfl⟩ := List.mem_map.mp h
  exact inside (o x g)

theorem atSink (l : vis m x) :
    row m a x (sink m j) n ↔ ∃ k, Scalar.data m a (source m x) j k ∧ n=k+1 := by
  unfold row vis hub tip sink at *
  grind

theorem scores (o : Over (vis m) w) :
    Sum (row m a) w (sink m j) n ↔
      ∃ k, Sum (Scalar.data m a) (project m w) j k ∧ n=k+w.length := by
  induction w generalizing n with
  | nil => simp [project,Sum]
  | cons x w ih =>
    have l := o x (by simp)
    have t : Over (vis m) w := fun _ y => o _ (List.mem_cons_of_mem _ y)
    simp only [Sum,ih t,atSink l,project,List.map_cons,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨p,s,rfl⟩,⟨q,b,rfl⟩,rfl⟩
      exact ⟨_,⟨p,q,s,b,rfl⟩,by omega⟩
    rintro ⟨_,⟨p,q,s,b,rfl⟩,rfl⟩
    exact ⟨_,_,⟨p,s,rfl⟩,⟨q,b,rfl⟩,by omega⟩

theorem shared (d : Mixed w) (h : Sum (row m a) w i n) :
    ∃ j, i=sink m j := by
  obtain ⟨x,p,y,q,e⟩ := d
  obtain ⟨_,b⟩ := common h _ p
  obtain ⟨_,c⟩ := common h _ q
  unfold row vis hub tip sink at b c
  unfold sink
  grind

theorem raise (o : Over (vis m) w) (d : Mixed w)
    (p : Best (Scalar.data m a) (project m w) j k) :
    Best (row m a) w (sink m j) (k+w.length) := by
  refine ⟨(scores o).mpr ⟨k,p.1,rfl⟩,fun i n h => ?_⟩
  obtain ⟨c,rfl⟩ := shared d h
  obtain ⟨v,s,rfl⟩ := (scores o).mp h
  have := p.2 c v s
  unfold Before sink at *
  omega

theorem down (o : Over (vis m) w) (p : Best (row m a) w (sink m j) n) :
    ∃ k, Best (Scalar.data m a) (project m w) j k ∧ n=k+w.length := by
  obtain ⟨k,v,rfl⟩ := (scores o).mp p.1
  refine ⟨k,⟨v,fun i n s => ?_⟩,rfl⟩
  have := p.2 _ _ ((scores o).mpr ⟨_,s,rfl⟩)
  unfold Before sink at *
  omega

#print axioms raise
#print axioms down
end QueryDAG
end Envelope
