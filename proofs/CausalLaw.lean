import CausalStore
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat}

theorem works (b : Room n src dst f) : Works n src dst f (remember n src f (E:=E)) := by
  refine ⟨by simp [remember,used,pack],?_⟩
  intro q e v p
  refine ⟨?_,Causal.allowed _,Causal.fits b⟩
  obtain ⟨r,j⟩ := e
  cases j with
  | false => cases r <;> exact True.intro
  | true =>
    cases r with
    | error d =>
      obtain ⟨_,_,u⟩ := Residence.cut (by simp [Fits]) p
      cases u with
      | step h _ _ _ => cases h
    | ok x =>
      obtain ⟨a,h⟩ := previous (by simp [Fits]) p
      apply stores.mpr
      refine ⟨by simpa,?_,x,rfl,a⟩
      rw [usedMap]
      exact List.mem_map.mpr ⟨x,by simpa using h,rfl⟩

theorem law : Online n E src dst f ↔ Room n src dst f :=
  ⟨Causal.necessary,fun h => ⟨_,works h⟩⟩

theorem offline (b : Room n src dst f) : Short n src dst f := by
  intro l v a
  by_cases z : l=[]
  · simp [z,pack,Fits]
  have t := List.length_pos_iff.mpr z
  have d := distinct f l
  have s : pack f l⊆l.map f := fun _ h => List.mem_map.mpr (Cache.mem.mp h)
  have k := d.length_le_of_subset s
  rw [List.length_map] at k
  apply b _ d (by omega)
  intro y m
  obtain ⟨x,h,rfl⟩ := Cache.mem.mp m
  exact ⟨x,rfl,shrink v (by simp) (by simpa)⟩

#print axioms works
#print axioms law
#print axioms offline
end Causal
end Cache
