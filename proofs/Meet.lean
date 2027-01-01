import Shared
namespace Shared
variable {X : Type} {F R : Family X} {s : Mask X}

def Meet (R : Family X) := ∀ a b, R a → R b → R (fun i => a i ∧ b i)

/-- Only finitely many *tests*, even on an infinite set of coordinates.
    Intersect one positive countermodel per nonforced test. -/
theorem realize (closed : Meet R) (live : ∃ g, R g ∧ Sub s g) (ts : List (Mask X)) :
    ∃ g, R g ∧ Sub s g ∧ ∀ t ∈ ts, Sub t g → Sub t (hull R s) := by
  induction ts with
  | nil =>
    obtain ⟨g,r,p⟩ := live
    exact ⟨g,r,p,fun _ m => by cases m⟩
  | cons t ts ih =>
    obtain ⟨g,r,p,z⟩ := ih
    by_cases yes : Sub t (hull R s)
    · refine ⟨g,r,p,?_⟩
      intro u hu
      rcases List.mem_cons.mp hu with rfl|m
      · exact fun _ => yes
      · exact z u m
    have ex : ∃ b, R b ∧ Sub s b ∧ ¬ Sub t b := by
      apply Classical.byContradiction
      intro no
      apply yes
      intro i ti b rb sb
      exact (Classical.byContradiction fun nb => no ⟨b,rb,sb,nb⟩ : Sub t b) i ti
    obtain ⟨b,rb,sb,bad⟩ := ex
    refine ⟨_,closed _ _ r rb,fun i h => ⟨p i h,sb i h⟩,?_⟩
    intro u hu sub
    rcases List.mem_cons.mp hu with rfl|m
    · exact False.elim (bad (fun i h => (sub i h).2))
    · exact z u m (fun i h => (sub i h).1)

theorem finiteTest (closed : Meet R) (live : ∃ g, R g ∧ Sub s g)
    (finite : ∃ ts : List (Mask X), ∀ t, F t → t ∈ ts) :
    Safe R F s ↔ criterion R F s := by
  refine ⟨fun safe => ?_,sufficient⟩
  obtain ⟨ts,f⟩ := finite
  obtain ⟨g,rg,p,z⟩ := realize closed live ts
  intro i si b rb cover
  have rows : Rows F g (fun j => g j ∧ b j) := by
    intro t ft
    exact ⟨fun tg j hj => ⟨tg j hj,cover j ⟨t,ft,z t (f t ft) tg,hj⟩⟩,
      fun q j h => (q j h).1⟩
  exact ((safe _ _ rg (closed g b rg rb) rows).mp p i si).2

namespace Negative
def single (a : X) : Mask X := fun x => x = a
def duo : Family Bool := fun g => g = single true ∨ g = single false
def asks : Family Bool := fun t => t = single false

theorem notClosed : Safe duo asks (single true) ∧ ¬ criterion duo asks (single true) := by
  constructor
  · rintro g k (rfl|rfl) (rfl|rfl) r <;> try exact Iff.rfl
    all_goals
      have := r (single false) rfl
      simp [Sub,single] at this
  · intro c
    have h := c true rfl (single false) (Or.inr rfl)
    apply (show true ≠ false by decide)
    apply h
    rintro i ⟨t,rfl,_,hi⟩
    exact hi

/-- Coordinate zero is s, all others form the observed infinite tail. -/
def tailRow (n : Nat) : Mask Nat := fun i => i = 0 ∨ n < i
def empty : Mask Nat := fun _ => False
def tails : Family Nat := fun g => g = empty ∨ ∃ n, g = tailRow n
def probes : Family Nat := fun t => ∃ n, t = single (n+1)

theorem infinite : Meet tails ∧ tails (fun _ => True) ∧
    Safe tails probes (single 0) ∧ ¬ criterion tails probes (single 0) := by
  refine ⟨?_,?_,?_,?_⟩
  · rintro a b (rfl|⟨n,rfl⟩) (rfl|⟨m,rfl⟩)
    · left; funext i; simp [empty]
    · left; funext i; simp [empty]
    · left; funext i; simp [empty]
    · right; refine ⟨max n m,?_⟩
      funext i; apply propext; unfold tailRow; omega
  · right; refine ⟨0,?_⟩
    funext i; apply propext; simp only [tailRow,true_iff]; omega
  · have diff : ∀ n, ¬ Rows probes empty (tailRow n) := by
      intro n rows
      have p := rows _ ⟨n,rfl⟩
      simp [Sub,single,empty,tailRow] at p
    rintro a b (rfl|⟨n,rfl⟩) (rfl|⟨m,rfl⟩) rows
    · exact Iff.rfl
    · exact False.elim (diff m rows)
    · exact False.elim (diff n (fun t f => (rows t f).symm))
    · simp [Sub,single,tailRow]
  · intro c
    apply c 0 rfl empty (Or.inl rfl)
    rintro i ⟨t,⟨n,rfl⟩,p,_⟩
    have h := p (n+1) rfl (tailRow (n+1)) (Or.inr ⟨_,rfl⟩) (by simp [Sub,single,tailRow])
    simp [tailRow] at h

#print axioms Shared.finiteTest
#print axioms notClosed
#print axioms infinite
end Negative
end Shared
