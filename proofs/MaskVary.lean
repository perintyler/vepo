import MaskTrim
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

def tiny (X : Type) := ∀ x y z : X, x=y ∨ x=z ∨ y=z

theorem interpolate (w : tiny X) (u : Span fs (ones X)) (m : f∈fs) {x y : X}
    (h : f x≠f y) (g : Feature X) : Span fs g := by
  let a := (g x-g y)*(f x-f y)⁻¹
  let b := g y-a*f y
  have e : g=(fun z => a*f z+b*ones X z) := by
    funext z
    have p : f x-f y≠0 := by grind
    have q : a*(f x-f y)=g x-g y := by
      rw [show a=(g x-g y)*(f x-f y)⁻¹ by rfl,Rat.mul_assoc,
        Rat.inv_mul_cancel _ p,Rat.mul_one]
    simp only [ones,Rat.mul_one,b]
    rcases w x y z with rfl|rfl|rfl <;> grind
  rw [e]
  exact .add (.scale _ (.feature m)) (.scale _ u)

theorem varying {x y : X} (u : Span (pack bs) (tensor a f)) (v : f x≠f y)
    (h : ∀ b∈bs, ∀ g∈b.2, g x≠g y → covers b.2 fs) :
    Span (eligible bs fs) a := by
  have w {g : Feature (X × S)} (p : Span (pack bs) g) :
      Span (eligible bs fs) (fun s => g (x,s)-g (y,s)) := by
    induction p with
    | zero => simp only [Rat.sub_self];exact .zero
    | feature m =>
      obtain ⟨b,n,l⟩ := List.mem_flatMap.mp m
      obtain ⟨g,r,rfl⟩ := List.mem_map.mp l
      by_cases q : g x=g y
      · simp only [tensor,q,Rat.sub_self];exact .zero
      have z : b.1∈eligible bs fs :=
        List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨n,decide_eq_true (h _ n _ r q)⟩,rfl⟩
      rw [show (fun s => tensor b.1 g (x,s)-tensor b.1 g (y,s))=
        (fun s => (g x-g y)*b.1 s) by funext s;simp only [tensor];grind]
      exact .scale _ (.feature z)
    | @add g k _ _ l r =>
      rw [show (fun s => g (x,s)+k (x,s)-(g (y,s)+k (y,s)))=
        (fun s => g (x,s)-g (y,s)+(k (x,s)-k (y,s))) by funext s;grind]
      exact .add l r
    | @scale c g _ p =>
      rw [show (fun s => c*g (x,s)-c*g (y,s))=(fun s => c*(g (x,s)-g (y,s)))
        by funext s;grind]
      exact .scale c p
  have l : f x-f y≠0 := by grind
  have e : (fun s => (f x-f y)⁻¹*(tensor a f (x,s)-tensor a f (y,s)))=a := by
    funext s
    rw [show tensor a f (x,s)-tensor a f (y,s)=(f x-f y)*a s by simp only [tensor];grind,
      ← Rat.mul_assoc,Rat.inv_mul_cancel _ l,Rat.one_mul]
  exact e ▸ Span.scale (f x-f y)⁻¹ (w u)

#print axioms varying
end Schedule
end Shared
