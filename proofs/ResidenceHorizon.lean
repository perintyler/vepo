import ResidenceLive
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat}

theorem realize (b : Short n src dst f) (v : Plan src p t) (l : p.length+t.length≤n) :
    Plan dst (pack f (trim p t)) (t.map (Cache.encode f)) := by
  induction v with
  | stop => exact .stop
  | @step pre post e rest hit ok fits _ ih =>
    have g := grow ok fits
    simp only [List.length_cons] at l
    apply Plan.step _ _ _ (ih (by omega))
    · obtain ⟨r,j⟩ := e
      cases j <;> cases r <;> simp only [Hit,Cache.encode] at hit ⊢
      next x =>
        exact Cache.mem.mpr ⟨x,included.mpr ⟨hit,by simp [used,Except.toOption]⟩,rfl⟩
    · intro y m
      obtain ⟨x,h,rfl⟩ := Cache.mem.mp m
      obtain ⟨a,d⟩ := included.mp h
      rcases ok _ a with w|w
      · exact .inl (Cache.mem.mpr ⟨_,included.mpr ⟨w,later d⟩,rfl⟩)
      obtain ⟨r,j⟩ := e
      change r=.ok x at w
      subst r
      exact .inr rfl
    apply b _ (trimmed fits _)
    have z := Residence.length fits rest
    have m := List.length_filter_le (fun x => by classical exact decide (x∈used rest)) post
    change (trim post rest).length≤post.length at m
    omega

theorem horizon : Within n E src dst f ↔ Short n src dst f := by
  refine ⟨necessary,?_⟩
  intro b t l v
  exact realize b v (by simpa)

theorem law : Preserves E src dst f ↔ Budget src dst f := by
  constructor
  · intro h l v
    exact forced (h _ (possible v))
  intro b t v
  exact (horizon (n:=t.length)).mpr (fun l h _ => b l h) _ (Nat.le_refl _) v

#print axioms realize
#print axioms horizon
#print axioms law
end Residence
end Cache
