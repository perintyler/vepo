import ResidenceHorizon
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem thin (f : X → K) (l : List X) :
    ∃ m, m⊆l ∧ m.map f=pack f l := by
  induction l with
  | nil => exact ⟨[],by simp [pack]⟩
  | cons x l ih =>
    obtain ⟨m,s,t⟩ := ih
    simp only [pack]
    split
    · exact ⟨m,fun _ h => List.mem_cons_of_mem x (s h),t⟩
    exact ⟨x::m,List.cons_subset_cons _ s,by rw [List.map_cons,t]⟩

theorem witness {n : Nat} (h : ¬Within n E src dst f) :
    ∃ m, Fits src m ∧ 2*m.length≤n ∧ (m.map f).Nodup ∧ ¬Fits dst (m.map f) ∧
      Plan src [] (twice E m) ∧ ¬ Plan dst [] ((twice E m).map (Cache.encode f)) := by
  rw [horizon,Short] at h
  apply Classical.byContradiction
  intro e
  apply h
  intro l v b
  apply Classical.byContradiction
  intro u
  obtain ⟨m,s,t⟩ := thin f l
  have d : (m.map f).Nodup := by rw [t];exact distinct ..
  have a : m.Nodup := (List.pairwise_map.mp d).imp (fun e a => e (congrArg f a))
  have k := shrink v a s
  have j := a.length_le_of_subset s
  apply e
  refine ⟨m,k,by omega,d,by rwa [t],possible k,?_⟩
  intro r
  apply u
  apply shrink (forced r) (distinct ..)
  rw [← t]
  intro y z
  exact Cache.mem.mpr (List.mem_map.mp z)

#print axioms thin
#print axioms witness
end Residence
end Cache
