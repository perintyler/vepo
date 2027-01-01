import Projection
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}

def image (R : X → Y → Prop) (S : Mask X) : Mask Y := fun y => ∃ x, S x ∧ R x y
def pre (R : X → Y → Prop) (p : Mask Y) : Mask X := fun x => ∃ y, R x y ∧ p y

def Preserves (D : Mask X) (F : Family X) (G : Family Y) (R : X → Y → Prop) :=
  ∀ S T, Menu D S → Menu D T → Equal F S T → Equal G (image R S) (image R T)

def Pulls (D : Mask X) (F : Family X) (G : Family Y) (R : X → Y → Prop) :=
  ∀ p, G p → Force D F (pre R p)

variable {R : X → Y → Prop} {S : Mask X} {p : Mask Y}
  {D : Mask X} {F : Family X} {G : Family Y}

theorem pullHit : Hit (image R S) p ↔ Hit S (pre R p) := by
  constructor
  · exact fun ⟨y,⟨x,a,b⟩,c⟩ => ⟨x,a,y,b,c⟩
  · exact fun ⟨x,a,y,b,c⟩ => ⟨y,⟨x,a,b⟩,c⟩

theorem reduction :
    Preserves D F G R ↔ ∀ p, G p → Safe (Domain D) F (pre R p) := by
  constructor
  · intro h p v
    apply testSafe.mpr
    intro S T a b e
    rw [← pullHit,← pullHit]
    exact h S T a b e p v
  · intro h S T a b e p v
    rw [pullHit,pullHit]
    exact testSafe.mp (h p v) S T a b e

theorem exactMap (u : F (fun _ => True)) :
    Preserves D F G R ↔ ∀ p, G p → Guard D F (pre R p) := by
  rw [reduction]
  simp only [guardLaw u]

theorem finiteMap {is : List I} (all : ∀ i, i∈is) {D : Mask (I → A)}
    {R : (I → A) → Y → Prop} :
    Preserves D (Views I A k) G R ↔ Pulls D (Views I A k) G R := by
  rw [reduction]
  unfold Pulls
  simp only [finiteCoordinates all,cylinders]

theorem sufficesMap (a : Pulls D F G R) {T : Mask X} (s : Sub S D)
    (t : Sub T D) (e : Equal F S T) : Equal G (image R S) (image R T) := by
  have go {U W : Mask X} (u : Sub U D) (v : Sub W D) (h : Equal F U W)
      (p) (m : G p) : Hit U (pre R p) → Hit W (pre R p) := by
    rintro ⟨x,b,r⟩
    obtain ⟨f,c,d,l⟩ := a p m x (u x b) r
    obtain ⟨y,i,j⟩ := (h f c).mp ⟨x,b,d⟩
    exact ⟨y,i,l y (v y i) j⟩
  intro p m
  rw [pullHit,pullHit]
  exact ⟨go s t e p m,go t s (fun f b => (e f b).symm) p m⟩

theorem compose {E : Mask Y} {L : Family Z} {T : Y → Z → Prop}
    (a : Pulls D F G R) (b : Pulls E G L T)
    (legal : ∀ x y, D x → R x y → E y) :
    Pulls D F L (fun x z => ∃ y, R x y ∧ T y z) := by
  rintro p m x u ⟨z,⟨y,s,t⟩,w⟩
  obtain ⟨q,h,i,j⟩ := b p m y (legal x y u s) ⟨z,t,w⟩
  obtain ⟨f,d,e,l⟩ := a q h x u ⟨y,s,i⟩
  refine ⟨f,d,e,?_⟩
  intro r v o
  obtain ⟨y',a',b'⟩ := l r v o
  obtain ⟨z',c',d'⟩ := j y' (legal r y' v a') b'
  exact ⟨z',⟨y',a',c'⟩,d'⟩

theorem unrestricted :
    Pulls D F G R ↔ ∀ S T, Sub S D → Sub T D → Equal F S T →
      Equal G (image R S) (image R T) := by
  refine ⟨fun a _ _ => sufficesMap a,?_⟩
  intro h p m x a r
  apply Classical.byContradiction
  intro no
  let T : Mask X := fun y => D y ∧ ¬ pre R p y
  let U : Mask X := fun y => y=x ∨ T y
  have same : Equal F U T := by
    intro f b
    constructor
    · rintro ⟨y,rfl|c,v⟩
      · apply Classical.byContradiction
        intro bad
        exact no ⟨f,b,v,fun z d w => Classical.byContradiction (fun l => bad ⟨z,⟨d,l⟩,w⟩)⟩
      · exact ⟨y,c,v⟩
    · exact fun ⟨y,c,v⟩ => ⟨y,.inr c,v⟩
  have z := h U T (by rintro _ (rfl|b); exact a; exact b.1) (fun _ b => b.1) same p m
  rw [pullHit,pullHit] at z
  obtain ⟨y,b,c⟩ := z.mp ⟨x,.inl rfl,r⟩
  exact b.2 c

#print axioms finiteMap
#print axioms compose
#print axioms unrestricted
end Menus
