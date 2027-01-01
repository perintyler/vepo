import GraphBook
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

def pairSet (m : Nat) := [0,twin m]

theorem active (l : 0<m) : Present (vis m) (row m a) (pairSet m) j ↔
    ∃ i, j=sink m i ∧ Present (Scalar.domain m) (Scalar.data m a) [0] i := by
  constructor
  · intro z
    have h := z 0 List.mem_cons_self
    rcases classify h with rfl|⟨i,rfl,p⟩
    · have t := z (twin m) (by simp [pairSet])
      rcases classify t with e|⟨k,e,_⟩ <;> unfold twin sink N at * <;> omega
    refine ⟨_,rfl,fun x v => ?_⟩
    obtain rfl := List.mem_singleton.mp v
    simpa [source] using p
  rintro ⟨i,rfl,d⟩
  obtain ⟨e,g,rfl⟩ := (Scalar.cache a l).covers 0 _ (d 0 List.mem_cons_self)
  have b := (certificate l a).correct (hidden m e)
    (List.mem_append_right _ (List.mem_map.mpr ⟨e,g,rfl⟩))
  obtain ⟨p,q,_⟩ := pair (m:=m) (hasZero g)
  intro x t
  exact ⟨_,b.1.1,by
    simp [pairSet] at t
    rcases t with rfl|rfl
    · exact p
    exact q,b.1.2.1⟩

theorem delta (p : Present (vis m) (row m a) (pairSet m) (sink m i)) :
    val (row m a) [0] [] (sink m i) = (Scalar.fee m a 0 i : Int)+1 := by
  obtain ⟨_,h,e⟩ := (atSink (show vis m 0 by unfold vis N;omega)).mp
    (shortest (reached (p 0 List.mem_cons_self))).1
  rw [h.2] at e
  simp [val,cost,e,source]

def Goal (m a j : Nat) := ∃ z, Face (vis m) (row m a) (pairSet m) [0] [] j z

theorem minima (l : 0<m) :
    Goal m a j ↔ ∃ i, j=sink m i ∧ Scalar.Goal m a i := by
  constructor
  · rintro ⟨z,t,e,b⟩
    obtain ⟨i,rfl,h⟩ := (active l).mp t
    refine ⟨i,rfl,_,h,rfl,fun d y => ?_⟩
    have g := (active (j:=sink m d) l).mpr ⟨d,rfl,y⟩
    have r := b _ g
    rw [delta g] at r
    rw [delta t] at e
    rw [Scalar.price0 h,Scalar.price0 y]
    omega
  rintro ⟨i,rfl,_,h,e,b⟩
  have t := (active (j:=sink m i) l).mpr ⟨i,rfl,h⟩
  refine ⟨_,t,rfl,fun d y => ?_⟩
  obtain ⟨k,rfl,p⟩ := (active l).mp y
  have r := b _ p
  rw [Scalar.price0 p] at r
  rw [Scalar.price0 h] at e
  rw [delta t,delta y]
  omega

#print axioms minima
end QueryDAG
end Envelope
