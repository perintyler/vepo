import BinaryBook
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}

open QueryDAG

theorem active (l : 0<m) : Present (vis m) (data m a) (pairSet m) j ↔
    ∃ i, j=sink m i ∧ (i=Scalar.A m ∨ i=Scalar.B m ∨ Scalar.privateID m i) := by
  constructor
  · intro z
    have h := z 0 List.mem_cons_self
    rcases classify h with rfl|⟨i,rfl,p⟩
    · have t := z (twin m) (by simp [pairSet])
      rcases classify t with e|⟨k,e,_⟩ <;> unfold twin sink N at * <;> omega
    exact ⟨_,rfl,p.2.imp_right (fun y => y.imp_right And.left)⟩
  rintro ⟨i,rfl,h⟩
  have d := (Scalar.enabled a l).mpr h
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


theorem delta (p : Present (vis m) (data m a) (pairSet m) (sink m i)) :
    val (data m a) [0] [] (sink m i) = if right m a i then 2 else 1 := by
  obtain ⟨_,e⟩ := (atSink (show vis m 0 by unfold vis N;omega)).mp
    (shortest (reached (p 0 List.mem_cons_self))).1
  simp [val,cost,e,source,fee];split <;> rfl

def Goal (m a j : Nat) := ∃ z, Face (vis m) (data m a) (pairSet m) [0] [] j z

theorem minima (l : 0<m) :
    Goal m a j ↔ ∃ i, j=sink m i ∧ (i=Scalar.A m ∨ Scalar.privateID m i ∧ a≠i) := by
  have g := (active (a:=a) (j:=sink m (Scalar.A m)) l).mpr ⟨_,rfl,.inl rfl⟩
  constructor
  · rintro ⟨z,t,e,b⟩
    obtain ⟨i,rfl,h⟩ := (active l).mp t
    refine ⟨i,rfl,?_⟩
    have f := b _ g
    rw [delta g] at f
    rw [delta t] at e
    unfold right Scalar.A Scalar.B Scalar.privateID at *
    grind
  rintro ⟨i,rfl,h⟩
  have t := (active (a:=a) (j:=sink m i) l).mpr
    ⟨i,rfl,h.imp_right (fun z => Or.inr z.1)⟩
  refine ⟨1,t,?_,fun d y => ?_⟩
  · rw [delta t]
    unfold right Scalar.A Scalar.B Scalar.privateID at *
    grind
  obtain ⟨k,rfl,_⟩ := (active l).mp y
  rw [delta y];split <;> decide

#print axioms minima
end BinaryQuery
end Envelope
