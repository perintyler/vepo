import CausalPast
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

open Classical in
noncomputable def remember (n : Nat) (src : Cap X) (f : X → K) : Rule K E :=
  fun p => if p.length<n then
    pack id ((used p).filter (fun k => decide (Eligible src f k)))
    else []

variable {n : Nat} {k : K} {q : List (Event K E)}

theorem stores : k∈remember n src f q ↔ q.length<n ∧ k∈used q ∧ Eligible src f k := by
  unfold remember
  split
  · next h => simp [Cache.mem,h]
  next h => simp [h]

theorem fits (b : Room n src dst f) : Fits dst (remember n src f q) := by
  by_cases h : q.length<n
  · have d : (remember n src f q).Nodup := by
      unfold remember
      rw [ite_eq_left h]
      exact distinct ..
    have s : remember n src f q ⊆ used q := fun _ m => (stores.mp m).2.1
    exact b _ d (Nat.lt_of_le_of_lt (Nat.le_trans (d.length_le_of_subset s)
      (List.length_filterMap_le ..)) h) (fun _ m => (stores.mp m).2.2)
  simp [remember,h,Fits]

theorem allowed (e : Event K E) :
    Allowed (remember n src f q) e (remember n src f (q++[e])) := by
  intro y m
  obtain ⟨b,h,g⟩ := stores.mp m
  obtain ⟨t,a,v⟩ := List.mem_filterMap.mp h
  rw [List.mem_append,List.mem_singleton] at a
  rcases a with a|rfl
  · exact .inl (stores.mpr ⟨by simp at b;omega,List.mem_filterMap.mpr ⟨_,a,v⟩,g⟩)
  right
  cases w : t.1 <;> simp [w,Except.toOption] at v ⊢ <;> assumption

#print axioms stores
#print axioms fits
#print axioms allowed
end Causal
end Cache
