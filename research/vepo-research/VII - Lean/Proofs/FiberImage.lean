import MaskEmpty
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

def along (h : Y → X) (f : Feature X) : Feature Y := fun y => f (h y)
def imageCols (h : Y → X) (fs : List (Feature X)) := fs.map (along h)

def determines (h : Y → X) (fs : List (Feature X)) :=
  ∀ f, Span fs f → (∀ y, f (h y)=0) → ∀ x, f x=0

theorem alongSpan (h : Y → X) (p : Span fs f) : Span (imageCols h fs) (along h f) := by
  induction p with
  | zero => exact .zero
  | feature m => exact .feature (List.mem_map_of_mem m)
  | add _ _ l r => exact .add l r
  | scale c _ r => exact .scale c r

theorem imageCover (h : Y → X) (p : covers fs gs) :
    covers (imageCols h fs) (imageCols h gs) := by
  intro g m
  obtain ⟨f,l,rfl⟩ := List.mem_map.mp m
  exact alongSpan h (p _ l)

theorem liftAlong (p : Span (imageCols h fs) u) :
    ∃ g, Span fs g ∧ along h g=u := by
  induction p with
  | zero => exact ⟨_,.zero,rfl⟩
  | feature m =>
    obtain ⟨f,n,rfl⟩ := List.mem_map.mp m
    exact ⟨_,.feature n,rfl⟩
  | add _ _ l r =>
    obtain ⟨_,a,rfl⟩ := l
    obtain ⟨_,b,rfl⟩ := r
    exact ⟨_,.add a b,rfl⟩
  | scale c _ p =>
    obtain ⟨_,a,rfl⟩ := p
    exact ⟨_,.scale c a,rfl⟩

theorem imageFree (p : free fs) (d : determines h fs) : free (imageCols h fs) := by
  induction fs with
  | nil => trivial
  | cons f fs ih =>
    refine ⟨fun w => p.1 ?_,ih p.2 (fun _ m => d _ (more m f))⟩
    obtain ⟨g,l,t⟩ := liftAlong (fs:=fs) (h:=h) (u:=along h f) w
    have a := d _ (subtract (more l f) (.feature List.mem_cons_self))
      (fun y => by change g (h y)-f (h y)=0;rw [show g (h y)=f (h y) from congrFun t y,Rat.sub_self])
    have e : g=f := by funext x;have b : g x-f x=0 := a x;grind
    exact e ▸ l

#print axioms imageFree
end Schedule
end Shared
