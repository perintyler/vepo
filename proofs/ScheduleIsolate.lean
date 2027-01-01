import ScheduleLaw
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

variable {b d : Feature S} {c : Rat}

def given (bs : List (Block X S)) (a : Feature S) (fs : List (Feature X)) :=
  ∀ f∈fs, Span (pack bs) (tensor a f)

theorem recoverMask (h : Span (pack bs) (tensor a f)) {x : X} (l : f x≠0) :
    Span (masks bs) a := by
  have e : (fun s => (f x)⁻¹*tensor a f (x,s))=a := by
    funext s
    simp only [tensor,Rat.mul_comm (a s),← Rat.mul_assoc,Rat.inv_mul_cancel _ l,Rat.one_mul]
  exact e ▸ Span.scale (f x)⁻¹ (sectionSpan h x)

theorem shrink {u : Feature (X × S)} (h : Span (pack ((b,gs)::bs)) u)
    (w : ∀ x, Span (masks bs) (fun s => u (x,s))) (v : ¬Span (masks bs) b) :
    Span (pack bs) u := by
  obtain ⟨f,l,p⟩ := pull h
  have e : f=(fun _ => 0) := by
    funext x
    apply Classical.byContradiction
    intro g
    have t := subtract (w x) (sectionSpan p x)
    have a : (fun s => (f x)⁻¹*(u (x,s)-(u (x,s)-tensor b f (x,s))))=b := by
      funext s
      have k (u v : Rat) : u-(u-v)=v := by grind
      simp only [k,tensor,Rat.mul_comm (b s),← Rat.mul_assoc,Rat.inv_mul_cancel _ g,Rat.one_mul]
    exact v (a ▸ Span.scale (f x)⁻¹ t)
  simpa only [e,tensor,Rat.mul_zero,Rat.sub_eq_add_neg,Rat.neg_zero,Rat.add_zero] using p

theorem isolate (w : ¬Span (masks bs) b) (e : ∀ s, a s=c*b s+d s)
    (n : Span (masks bs) d) (p : Span (pack ((b,gs)::bs)) (tensor a f)) :
    Span gs (fun x => c*f x) ∧ Span (pack bs) (tensor d f) := by
  obtain ⟨g,l,u⟩ := pull p
  have z (x : X) : c*f x=g x := by
    apply Classical.byContradiction
    intro v
    have r := sectionSpan u x
    have t := subtract r (Span.scale (f x) n)
    have y : (fun s => tensor a f (x,s)-tensor b g (x,s)-f x*d s)=
        (fun s => (c*f x-g x)*b s) := by
      funext s;simp only [tensor,e];grind
    rw [y] at t
    have h : c*f x-g x≠0 := by grind
    have j : (fun s => (c*f x-g x)⁻¹*((c*f x-g x)*b s))=b := by
      funext s;rw [← Rat.mul_assoc,Rat.inv_mul_cancel _ h,Rat.one_mul]
    exact w (j ▸ Span.scale (c*f x-g x)⁻¹ t)
  have y : (fun s => tensor a f s-tensor b g s)=tensor d f := by
    funext s
    simp only [tensor,e,← z];grind
  exact ⟨(funext z).symm ▸ l,y ▸ u⟩

#print axioms isolate
end Schedule
end Shared
