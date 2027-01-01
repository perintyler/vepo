import GraphTranscript
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

def twin (m : Nat) := m+2
def liftX (m x : Nat) := if x=0 then twin m else x
def expand (m : Nat) (w : Word) := w ++ w.map (liftX m)

theorem same (l : Scalar.domain m x) : source m x=x ∧ source m (liftX m x)=x ∧
    vis m x ∧ vis m (liftX m x) := by
  unfold Scalar.domain at l
  unfold source liftX vis twin N
  grind

theorem expanded (o : Over (Scalar.domain m) w) :
    Over (vis m) (expand m w) ∧ project m (expand m w)=w++w := by
  constructor
  · intro x p
    rcases List.mem_append.mp p with h|h
    · exact (same (o _ h)).2.2.1
    obtain ⟨i,z,rfl⟩ := List.mem_map.mp h
    exact (same (o _ z)).2.2.2
  simp only [project,expand,List.map_append,List.map_map]
  have keep (g : Nat → Nat) (f : ∀ x ∈ w, g x=x) : w.map g=w := by
    exact (List.map_congr_left f).trans (List.map_id w)
  have l : w.map (source m) = w := by
    exact keep _ (fun _ y => (same (o _ y)).1)
  have r : w.map (source m ∘ liftX m) = w := by
    exact keep _ (fun _ y => (same (o _ y)).2.1)
  rw [l,r]

theorem pair (p : 0 ∈ w) : 0 ∈ expand m w ∧ twin m ∈ expand m w ∧ Mixed (expand m w) := by
  have l : 0 ∈ expand m w := List.mem_append_left _ p
  have r : twin m ∈ expand m w := List.mem_append_right _ (List.mem_map.mpr ⟨0,p,rfl⟩)
  exact ⟨l,r,0,l,twin m,r,by unfold twin;omega⟩

theorem seedBest (o : Over (Scalar.domain m) w) (p : 0 ∈ w)
    (h : Best (Scalar.data m a) w i n) :
    Best (row m a) (expand m w) (sink m i) (n+n+(expand m w).length) := by
  obtain ⟨t,z⟩ := expanded o
  apply raise t (pair p).2.2
  rw [z]
  exact Cells.combine h h

theorem allCopies (p : source m x ∈ w) : x ∈ expand m w := by
  unfold source at p
  split at p
  · rename_i e
    subst x
    exact (pair p).2.1
  exact List.mem_append_left _ p

#print axioms seedBest
end QueryDAG
end Envelope
