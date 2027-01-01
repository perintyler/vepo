import SuffixInteractions
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {f : Bits → Int} {i j : Nat} {vs : List Nat} {x y : Bits} {tag : Nat → Nat}

def setAt (x : Bits) (i : Nat) (b : Bool) : Bits :=
  fun k => if k=i then b else x k

def marginal (f : Bits → Int) (i : Nat) (x : Bits) :=
  f (setAt x i true) - f (setAt x i false)

def Supported (vs : List Nat) (f : Bits → Int) :=
  ∀ x y : Bits, (∀ k∈vs, x k=y k) → f x=f y

def Respects (vs : List Nat) (f : Bits → Int) (tag : Nat → Nat) :=
  ∀ i∈vs, ∀ j∈vs, tag i≠tag j → ∀ x, mixed f i j x=0

theorem noChange (h : ∀ x, mixed f i j x=0) (b : Bool) (x : Bits) :
    marginal f i (setAt x j b)=marginal f i x := by
  have t : setAt x j (x j)=x := by funext k; simp [setAt];grind
  conv => rhs; rw [← t]
  specialize h x
  unfold mixed at h
  change f (corner i j true b x)-f (corner i j false b x)=
    f (corner i j true (x j) x)-f (corner i j false (x j) x)
  cases b <;> cases e : x j <;> omega

theorem editAll {P : Nat → Prop} (s : Supported vs f)
    (a : ∀ j∈vs, ¬P j → ∀ b x, f (setAt x j b)=f x)
    (p : ∀ k∈vs, P k → x k=y k) : f x=f y := by
  suffices ∀ us : List Nat, us⊆vs → (∀ k∈vs, k∉us → x k=y k) → f x=f y from
    this vs (fun _ m => m) (fun _ m r => (r m).elim)
  intro us
  induction us generalizing x with
  | nil => exact fun _ h => s x y (fun k m => h k m (by simp))
  | cons j us ih =>
    intro q h
    have t : j∈vs := q List.mem_cons_self
    have g : f (setAt x j (y j))=f x := by
      by_cases r : P j
      · exact congrArg f (by funext k; simp [setAt,← p j t r]; grind)
      exact a j t r _ _
    rw [← g]
    apply ih
    · intro k m b
      simp only [setAt]; split
      · subst k; rfl
      exact p k m b
    · exact fun k m => q (List.mem_cons_of_mem _ m)
    intro k m b
    simp only [setAt];split
    · subst k;rfl
    exact h k m (by simp [b]; assumption)

theorem localSlope (s : Supported vs f) (r : Respects vs f tag) (m : i∈vs)
    (h : ∀ k∈vs, tag i=tag k → x k=y k) : marginal f i x=marginal f i y := by
  apply editAll (P:=fun k => tag i=tag k) (vs:=vs) _ _ h
  · intro a b d
    have e (z : Bool) : f (setAt a i z)=f (setAt b i z) :=
      s _ _ (fun k n => by simp [setAt,d k n])
    rw [marginal,marginal,e,e]
  exact fun j n d => noChange (r i m j n d)

#print axioms localSlope
end Residual
end Alignment
end CutModel
