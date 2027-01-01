import FiberImage
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

theorem imageReflect (p : free (imageCols h fs)) : determines h fs := by
  induction fs with
  | nil =>
    intro f v _ x
    apply Classical.byContradiction
    intro g
    obtain ⟨_,m,_⟩ := nonzero v g
    cases m
  | cons f fs ih =>
    intro g v w x
    obtain ⟨c,t,n,e⟩ := decompose v
    by_cases z : c=0
    · have a : g=t := by funext u;rw [e,z,Rat.zero_mul,Rat.zero_add]
      rw [a] at w ⊢
      exact ih p.2 _ n w x
    have a : along h f=(fun y => (-c⁻¹)*along h t y) := by
      funext y
      have b : t (h y)=-(c*f (h y)) := by have := e (h y);have := w y;grind
      simp only [along,b]
      rw [show (-c⁻¹)*(-(c*f (h y)))=c⁻¹*(c*f (h y)) by grind,← Rat.mul_assoc,
        Rat.inv_mul_cancel _ z,Rat.one_mul]
    exact False.elim (p.1 (a.symm ▸ Span.scale (-c⁻¹) (alongSpan h n)))

theorem imageRank (h : Y → X) (fs : List (Feature X)) :
    rank (imageCols h fs)=rank fs ↔ determines h fs := by
  obtain ⟨l,u,v,_⟩ := choiceLaw fs
  rw [same (imageCover h v) (imageCover h u)]
  have e : rank fs=(imageCols h (chosen fs)).length := by simp [imageCols,rank]
  rw [e,full]
  exact ⟨fun p f r => imageReflect p f (pass u r),
    fun d => imageFree l (fun _ m => d _ (pass v m))⟩

theorem neverMore (h : Y → X) (fs : List (Feature X)) : rank (imageCols h fs)≤rank fs := by
  refine price.mp ⟨_,imageCover h (choiceLaw fs).2.1,?_⟩
  simp [imageCols,rank]

def separates (r : X → Prop) (fs : List (Feature X)) :=
  ∀ f, Span fs f → (∀ x, r x → f x=0) → ∀ x, f x=0

noncomputable def onRows (r : X → Prop) (fs : List (Feature X)) :=
  rank (imageCols (fun x : Subtype r => x.val) fs)

theorem restrictLaw (r : X → Prop) (fs : List (Feature X)) :
    onRows r fs=rank fs ↔ separates r fs := by
  rw [onRows,imageRank]
  exact ⟨fun p f v e => p f v (fun y => e _ y.property),
    fun p f v e => p f v (fun x m => e ⟨x,m⟩)⟩

#print axioms imageRank
#print axioms restrictLaw
end Schedule
end Shared
