import ScheduleIsolate
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical

noncomputable def eligible (bs : List (Block X S)) (fs : List (Feature X)) :=
  masks (bs.filter fun b => decide (covers b.2 fs))

theorem includeEligible (h : Span (eligible bs fs) a) : given bs a fs := by
  intro f m
  apply pass _ (scaleRight f h)
  intro t n
  obtain ⟨b,l,rfl⟩ := List.mem_map.mp n
  obtain ⟨⟨c,gs⟩,k,rfl⟩ := List.mem_map.mp l
  obtain ⟨u,w⟩ := List.mem_filter.mp k
  have p : covers gs fs := of_decide_eq_true w
  apply pass _ (scaleLeft c (p f m))
  exact includeAll (fun _ e => List.mem_flatMap.mpr ⟨_,u,e⟩)

theorem prune (w : free (masks bs)) (q : Span (masks bs) a) (h : given bs a fs) :
    Span (eligible bs fs) a := by
  induction bs generalizing a with
  | nil => exact q
  | cons b bs ih =>
    obtain ⟨b,gs⟩ := b
    obtain ⟨c,d,l,e⟩ := decompose (g:=b) (fs:=masks bs) q
    have p (f) (m : f∈fs) := isolate w.1 e l (gs:=gs) (h f m)
    have r := ih w.2 l (fun f m => (p f m).2)
    by_cases v : c=0
    · have z : a=d := by funext s;rw [e,v,Rat.zero_mul,Rat.zero_add]
      rw [z]
      apply pass _ r
      exact includeAll (by
        intro f m
        obtain ⟨t,n,rfl⟩ := List.mem_map.mp m
        obtain ⟨k,y⟩ := List.mem_filter.mp n
        exact List.mem_map.mpr ⟨t,List.mem_filter.mpr ⟨List.mem_cons_of_mem _ k,y⟩,rfl⟩)
    have u : covers gs fs := by
      intro f m
      have s : (fun x => c⁻¹*(c*f x))=f := by
        funext x;rw [← Rat.mul_assoc,Rat.inv_mul_cancel _ v,Rat.one_mul]
      exact s ▸ Span.scale c⁻¹ (p f m).1
    have z : eligible ((b,gs)::bs) fs=b::eligible bs fs := by
      simp [eligible,masks,u]
    rw [z,show a=(fun s => c*b s+d s) from funext e]
    exact .add (.scale c (.feature (by simp))) (more r b)

theorem eligibleLaw (w : free (masks bs)) :
    given bs a fs ↔ (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a := by
  constructor
  · intro h
    by_cases u : ∀ f∈fs, ∀ x, f x=0
    · exact Or.inl u
    simp only [Classical.not_forall] at u
    obtain ⟨f,l,x,p⟩ := u
    exact Or.inr (prune w (recoverMask (h f l) p) h)
  rintro (u|p)
  · intro f m
    rw [show tensor a f=(fun _ => 0) by funext z;simp [tensor,u f m,Rat.mul_zero]]
    exact .zero
  exact includeEligible p

#print axioms eligibleLaw
end Schedule
end Shared
