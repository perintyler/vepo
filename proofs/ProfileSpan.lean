import ProfileMeet
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Linear

abbrev Feature (X : Type) := X → Rat

inductive Span (fs : List (Feature X)) : Feature X → Prop
  | zero : Span fs (fun _ => 0)
  | feature {f} : f∈fs → Span fs f
  | add {f g} : Span fs f → Span fs g → Span fs (fun x => f x+g x)
  | scale (a : Rat) {f} : Span fs f → Span fs (fun x => a*f x)

variable {fs gs : List (Feature X)} {f g : Feature X}

def reset (x : X) (g f : Feature X) : Feature X :=
  fun y => f y - f x * ((g x)⁻¹ * g y)

theorem resetSelf (u : g x≠0) : reset x g g=(fun _ => 0) := by
  funext y
  simp [reset,← Rat.mul_assoc,Rat.mul_inv_cancel _ u,Rat.one_mul,Rat.sub_self]

theorem resetZero (v : f x=0) : reset x g f=f := by
  funext y
  simp [reset,v,Rat.zero_mul,Rat.sub_eq_add_neg,Rat.neg_zero,Rat.add_zero]

theorem resetAdd (f h : Feature X) :
    reset x g (fun y => f y+h y)=(fun y => reset x g f y+reset x g h y) := by
  funext y
  simp only [reset,Rat.sub_eq_add_neg,Rat.add_mul,Rat.neg_add,Rat.add_assoc]
  rw [Rat.add_left_comm (h y)]

theorem resetScale (a : Rat) (f : Feature X) :
    reset x g (fun y => a*f y)=(fun y => a*reset x g f y) := by
  funext y
  simp only [reset,Rat.sub_eq_add_neg,Rat.mul_add,Rat.mul_neg,Rat.mul_assoc]

theorem transport (a : ∀ h∈fs, Span gs (reset x g h)) (b : Span fs f) :
    Span gs (reset x g f) := by
  induction b with
  | zero => rw [resetZero (f:=fun _ : X => (0:Rat)) (x:=x) rfl];exact .zero
  | feature m => exact a _ m
  | add _ _ ih gh => rw [resetAdd];exact .add ih gh
  | scale v _ ih => rw [resetScale];exact .scale v ih

theorem nonzero (a : Span fs f) (b : f x≠0) : ∃ g∈fs, g x≠0 := by
  apply Classical.byContradiction
  intro h
  apply b
  clear b
  induction a with
  | zero => rfl
  | feature m => exact Classical.byContradiction fun v => h ⟨_,m,v⟩
  | add _ _ ih gh => simp [ih,gh,Rat.add_zero]
  | scale v _ ih => simp [ih,Rat.mul_zero]

theorem drop (a : Span fs f) (b : f x≠0) :
    ∃ gs : List (Feature X), gs.length+1=fs.length ∧
      ∀ h, Span fs h → h x=0 → Span gs h := by
  obtain ⟨g,m,u⟩ := nonzero a b
  obtain ⟨as',bs,rfl⟩ := List.append_of_mem m
  refine ⟨(as'++bs).map (reset x g),by simp;omega,?_⟩
  intro h k v
  rw [← resetZero (g:=g) v]
  apply transport _ k
  intro r n
  rcases List.mem_append.mp n with p|p
  · exact .feature (List.mem_map.mpr ⟨_,List.mem_append_left _ p,rfl⟩)
  rcases List.mem_cons.mp p with rfl|l
  · rw [resetSelf u];exact .zero
  exact .feature (List.mem_map.mpr ⟨_,List.mem_append_right _ l,rfl⟩)

#print axioms drop
end Linear
end Profiles
end Shared
