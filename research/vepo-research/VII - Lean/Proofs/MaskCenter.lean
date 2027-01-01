import MaskPrice
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

def withTruth (bs : List (Block X S)) : List (Block X S) := (ones S,[ones X])::bs

theorem truthUnit (u : unital bs) : unital (withTruth bs) := by
  intro b m
  rcases List.mem_cons.mp m with rfl|n
  · exact .feature (by simp)
  exact u _ n

theorem centeredSpan (u : unital bs) {g : Feature (X × S)} (x : X)
    (p : Span (pack (withTruth bs)) g) :
    Span (pack bs) (fun z => g z-g (x,z.2)) := by
  induction p with
  | zero => simp only [Rat.sub_self];exact .zero
  | feature m =>
    obtain ⟨b,l,v⟩ := List.mem_flatMap.mp m
    obtain ⟨f,n,rfl⟩ := List.mem_map.mp v
    rcases List.mem_cons.mp l with rfl|r
    · obtain rfl := List.mem_singleton.mp n
      simp only [tensor,ones,Rat.sub_self];exact .zero
    have t : Span (pack bs) (tensor b.1 f) :=
      .feature (List.mem_flatMap.mpr ⟨_,r,List.mem_map_of_mem n⟩)
    have h : Span (pack bs) (tensor b.1 (ones X)) :=
      liftOnes u (.feature (List.mem_map_of_mem r))
    have e : (fun z : X × S => tensor b.1 f (x,z.2))=(fun z => f x*tensor b.1 (ones X) z) := by
      funext z;simp only [tensor,ones];grind
    exact subtract t (e.symm ▸ Span.scale (f x) h)
  | @add g k _ _ l r =>
    rw [show (fun z => g z+k z-(g (x,z.2)+k (x,z.2)))=
        (fun z => g z-g (x,z.2)+(k z-k (x,z.2))) by funext z;grind]
    exact .add l r
  | @scale c g _ p =>
    rw [show (fun z => c*g z-c*g (x,z.2))=(fun z => c*(g z-g (x,z.2)))
        by funext z;grind]
    exact .scale c p

theorem centeredField (u : unital bs) (x : X)
    (p : Span (pack (withTruth bs)) (tensor a f)) :
    Span (pack bs) (tensor a (fun y => f y-f x)) := by
  have e : (fun z => tensor a f z-tensor a f (x,z.2))=tensor a (fun y => f y-f x) := by
    funext z;simp only [tensor];grind
  exact e ▸ centeredSpan u x p

#print axioms centeredField
end Schedule
end Shared
