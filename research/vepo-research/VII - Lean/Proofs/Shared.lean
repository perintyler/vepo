import History
namespace Shared
abbrev Mask (X : Type) := X → Prop
abbrev Family (X : Type) := Mask X → Prop
variable {X Q : Type}
def Sub (a b : Mask X) := ∀ i, a i → b i
def Key (F : Family X) (g : Mask X) : Mask X :=
  fun i => ∃ t, F t ∧ Sub t g ∧ t i
def Rows (F : Family X) (g k : Mask X) :=
  ∀ t, F t → (Sub t g ↔ Sub t k)
def Safe (R F : Family X) (s : Mask X) :=
  ∀ g k, R g → R k → Rows F g k → (Sub s g ↔ Sub s k)

variable {F R : Family X} {s g k : Mask X}
theorem shrink : Sub (Key F g) g := by
  rintro i ⟨_,_,h,m⟩
  exact h i m

theorem decode (f : F s) : Sub s g ↔ Sub s (Key F g) :=
  ⟨fun p _ h => ⟨s,f,p,h⟩,fun p i h => shrink i (p i h)⟩

theorem complete : Rows F g k ↔ Key F g = Key F k := by
  constructor
  · intro r
    funext i
    apply propext
    constructor
    · rintro ⟨t,f,p,h⟩; exact ⟨t,f,(r t f).mp p,h⟩
    · rintro ⟨t,f,p,h⟩; exact ⟨t,f,(r t f).mpr p,h⟩
  · intro e t f
    rw [decode (g:=g) f,decode (g:=k) f,e]

def hull (R : Family X) (s : Mask X) : Mask X :=
  fun i => ∀ g, R g → Sub s g → g i

theorem extensive : Sub s (hull R s) := fun i h _ _ p => p i h

theorem forced (r : R g) (p : Sub s g) : Sub (hull R s) g :=
  fun _ h => h _ r p

def criterion (R F : Family X) (s : Mask X) :=
  Sub s (hull R (Key F (hull R s)))

theorem sufficient (c : criterion R F s) : Safe R F s := by
  have move : ∀ a b, R a → R b → Rows F a b → Sub s a → Sub s b := by
    intro a b ra rb rows p i hi
    apply c i hi b rb
    rintro j ⟨t,f,tg,tj⟩
    exact (rows t f).mp (fun z h => forced ra p z (tg z h)) _ tj
  exact fun a b ra rb rows => ⟨move a b ra rb rows,
    move b a rb ra (fun t f => (rows t f).symm)⟩

theorem test (first : R (hull R s)) (second : R (hull R (Key F (hull R s)))) :
    Safe R F s ↔ criterion R F s := by
  refine ⟨fun a => ?_,sufficient⟩
  have r : Rows F (hull R s) (hull R (Key F (hull R s))) := by
    intro t f
    exact ⟨fun p i h => extensive i ⟨t,f,p,h⟩,
      fun p i h => forced first shrink i (p i h)⟩
  exact (a _ _ first second r).mp extensive

theorem unrestricted :
    Safe (fun _ => True) F s ↔ Sub s (Key F s) := by
  have idh : ∀ t : Mask X, hull (fun _ => True) t = t := by
    intro t
    funext i
    exact propext ⟨fun p => p t trivial (fun _ h => h),extensive i⟩
  rw [test trivial trivial,criterion,idh,idh]

#print axioms complete
#print axioms sufficient
#print axioms test
#print axioms unrestricted
end Shared
