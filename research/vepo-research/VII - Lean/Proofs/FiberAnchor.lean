import FiberLaw
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

def anchor (r : X × S → Prop) (ms : List (Feature S)) :=
  ∃ x, separates (fun s => r (x,s)) (ones S::ms)

theorem anchorEnough (u : unital bs) (p : locally r (masks bs)) (q : anchor r (masks bs)) :
    separates r (pack (withTruth bs)) := by
  intro f h v z
  obtain ⟨x,d⟩ := q
  have k : ∀ s, f (x,s)=0 := d _ (sectionSpan h x) (fun _ m => v _ m)
  have w := localEnough p _ (centeredSpan u x h)
    (fun t l => by simp only [v _ l,k,Rat.sub_self]) z
  simpa only [k,Rat.sub_eq_add_neg,Rat.neg_zero,Rat.add_zero] using w

theorem noOne {t : S → Prop} (p : separates t ms) (q : ¬separates t (ones S::ms)) :
    ¬Span ms (ones S) := by
  intro v
  apply q
  intro f m
  apply p
  apply pass _ m
  intro g l
  rcases List.mem_cons.mp l with rfl|n
  · exact v
  exact .feature n

theorem representOne {t : S → Prop} (p : separates t ms) (q : ¬separates t (ones S::ms)) :
    ∃ f, Span ms f ∧ ∀ s, t s → f s=1 := by
  simp only [separates,Classical.not_forall] at q
  obtain ⟨f,l,h,s,v⟩ := q
  obtain ⟨c,g,w,e⟩ := decompose l
  have y : c≠0 := by
    intro m
    have a : f=g := by funext j;rw [e,m,Rat.zero_mul,Rat.zero_add]
    exact v (p _ (a.symm ▸ w) h s)
  refine ⟨_,Span.scale (-c⁻¹) w,?_⟩
  intro j k
  have b := e j
  rw [ones,h _ k] at b
  have n : g j= -c := by grind
  change -c⁻¹*g j=1
  rw [n,show -c⁻¹*(-c)=c⁻¹*c by grind,Rat.inv_mul_cancel _ y]

#print axioms anchorEnough
#print axioms representOne
end Schedule
end Shared
