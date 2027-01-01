import Shared
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}

def Hit (S q : Mask X) := ∃ x, S x ∧ q x
def Equal (F : Family X) (S T : Mask X) := ∀ q, F q → (Hit S q ↔ Hit T q)
def absent (S : Mask X) : Mask X := fun x => ¬S x
def Menu (D S : Mask X) := Sub S D ∧ (∃ x, S x) ∧ ∃ xs : List X, ∀ x, S x → x∈xs
def Domain (D : Mask X) : Family X := fun s => ∃ S, Menu D S ∧ s=absent S
def Guard (D : Mask X) (F : Family X) (q : Mask X) :=
  ∀ x, D x → q x → ∀ xs : List X,
    ∃ f, F f ∧ f x ∧ ∀ y∈xs, D y → f y → q y
def Force (D : Mask X) (F : Family X) (q : Mask X) :=
  ∀ x, D x → q x → ∃ f, F f ∧ f x ∧ ∀ y, D y → f y → q y
variable {D S T q : Mask X} {F : Family X}

theorem miss : Sub q (absent S) ↔ ¬Hit S q := by
  constructor
  · exact fun h ⟨x,m,v⟩ => h x v m
  · exact fun h x v m => h ⟨x,m,v⟩

theorem not_iff_not {a b : Prop} : (¬a ↔ ¬b) ↔ (a ↔ b) := by grind
theorem rows : Equal F S T ↔ Rows F (absent S) (absent T) := by
  unfold Equal Rows
  simp only [miss,not_iff_not]

theorem sharedKey : Equal F S T ↔ Key F (absent S) = Key F (absent T) :=
  rows.trans complete

theorem transfer (c : Guard D F q) (s : Menu D S) (t : Menu D T) (e : Equal F S T) :
    Hit S q → Hit T q := by
  rintro ⟨x,a,h⟩
  obtain ⟨xs,m⟩ := t.2.2
  obtain ⟨f,u,v,z⟩ := c x (s.1 x a) h xs
  obtain ⟨y,b,i⟩ := (e f u).mp ⟨x,a,v⟩
  exact ⟨y,b,z y (m y b) (t.1 y b) i⟩

theorem testSafe : Safe (Domain D) F q ↔
    ∀ S T, Menu D S → Menu D T → Equal F S T → (Hit S q ↔ Hit T q) := by
  constructor
  · intro s M N a b e
    have h := s _ _ ⟨_,a,rfl⟩ ⟨_,b,rfl⟩ (rows.mp e)
    rwa [miss,miss,not_iff_not] at h
  · rintro s _ _ ⟨M,a,rfl⟩ ⟨N,b,rfl⟩ e
    rw [miss,miss,not_iff_not]
    exact s M N a b (rows.mpr e)

theorem guardLaw (all : F (fun _ => True)) : Safe (Domain D) F q ↔ Guard D F q := by
  rw [testSafe]
  constructor
  · intro h x a b xs
    apply Classical.byContradiction
    intro bad
    let T : Mask X := fun y => y∈xs ∧ D y ∧ ¬ q y
    have shadow (f) (u : F f) (v : f x) : Hit T f := by
      apply Classical.byContradiction
      intro no
      exact bad ⟨f,u,v,fun y m d z => Classical.byContradiction (fun r =>
        no ⟨y,⟨m,d,r⟩,z⟩)⟩
    obtain ⟨i,t,_⟩ := shadow _ all trivial
    have mt : Menu D T := ⟨fun _ s => s.2.1,⟨_,t⟩,xs,fun _ s => s.1⟩
    let S : Mask X := fun y => y=x ∨ T y
    have ms : Menu D S := by
      refine ⟨?_,⟨x,.inl rfl⟩,x::xs,?_⟩
      · rintro y (rfl|z)
        · exact a
        · exact z.2.1
      · rintro y (rfl|z)
        · simp
        · exact List.mem_cons_of_mem _ z.1
    have e : Equal F S T := by
      intro f u
      constructor
      · rintro ⟨y,rfl|z,v⟩
        · exact shadow f u v
        · exact ⟨y,z,v⟩
      · exact fun ⟨y,z,v⟩ => ⟨y,.inr z,v⟩
    obtain ⟨_,y,z⟩ := (h S T ms mt e).mp ⟨x,.inl rfl,b⟩
    exact y.2.2 z
  · intro c _ _ s t e
    exact ⟨transfer c s t e,transfer c t s (fun f u => (e f u).symm)⟩

theorem weaken (h : Force D F q) : Guard D F q := by
  intro x a b _
  obtain ⟨f,z,l,p⟩ := h x a b
  exact ⟨f,z,l,fun y _ => p y⟩
#print axioms sharedKey
#print axioms guardLaw
end Menus
