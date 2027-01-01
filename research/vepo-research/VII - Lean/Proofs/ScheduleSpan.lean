import ProfileAffine
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

def covers (fs gs : List (Feature X)) := ∀ g∈gs, Span fs g

def free : List (Feature X) → Prop
  | [] => True
  | f::fs => ¬Span fs f ∧ free fs

theorem includeAll (h : ∀ g∈gs, g∈fs) : covers fs gs :=
  fun _ m => .feature (h _ m)

theorem pass (h : covers fs gs) (v : Span gs f) : Span fs f := by
  induction v with
  | zero => exact .zero
  | feature m => exact h _ m
  | add _ _ l r => exact .add l r
  | scale a _ p => exact .scale a p

theorem chain (l : covers fs us) (r : covers us gs) : covers fs gs :=
  fun _ m => pass l (r _ m)

theorem self (fs : List (Feature X)) : covers fs fs := includeAll (fun _ m => m)

theorem both (l : covers fs us) (r : covers gs vs) :
    covers (fs++gs) (us++vs) := by
  intro g m
  rcases List.mem_append.mp m with p|p
  · exact pass (includeAll (fun _ h => List.mem_append_left _ h)) (l _ p)
  exact pass (includeAll (fun _ h => List.mem_append_right _ h)) (r _ p)

theorem more (h : Span fs f) (g : Feature X) : Span (g::fs) f :=
  pass (includeAll (fun _ m => List.mem_cons_of_mem _ m)) h

theorem subtract (h : Span fs f) (v : Span fs g) : Span fs (fun x => f x-g x) := by
  rw [show (fun x => f x-g x)=(fun x => f x+(-1)*g x) by funext x; grind]
  exact .add h (.scale _ v)

theorem decompose (p : Span (g::fs) f) :
    ∃ a : Rat, ∃ v, Span fs v ∧ ∀ x, f x=a*g x+v x := by
  induction p with
  | zero => exact ⟨0,_,.zero,fun x => by grind⟩
  | feature m =>
    rcases List.mem_cons.mp m with rfl|e
    · exact ⟨1,_,.zero,fun x => by grind⟩
    exact ⟨0,_,.feature e,fun x => by grind⟩
  | add _ _ l r =>
    obtain ⟨a,u,m,e⟩ := l
    obtain ⟨b,v,n,w⟩ := r
    exact ⟨a+b,_,.add m n,fun x => by simp only [e,w];grind⟩
  | scale s _ ih =>
    obtain ⟨a,u,m,e⟩ := ih
    exact ⟨s*a,_,.scale s m,fun x => by simp only [e];grind⟩

theorem recover (p : Span (g::fs) f) (h : ¬Span fs f) : Span (f::fs) g := by
  obtain ⟨a,v,m,e⟩ := decompose p
  have z : a≠0 := by
    intro w
    have l : f=v := by funext x;rw [e,w,Rat.zero_mul,Rat.zero_add]
    exact h (l.symm ▸ m)
  have r : g=(fun x => a⁻¹*(f x-v x)) := by
    funext x
    rw [e,Rat.add_sub_cancel,← Rat.mul_assoc,Rat.inv_mul_cancel _ z,Rat.one_mul]
  rw [r]
  exact .scale _ (subtract (.feature (by simp)) (more m f))

#print axioms recover
end Schedule
end Shared
