import DiagnosticLaw
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

def Local (D : Signal P C) (k : P → K) (R : Family P) :=
  ∀ S, (∀ f, S f → R f) → Find D 1 S → Ready D k 1 S nilMask

theorem extraSeen {B : Mask P} (p : Ready D k n R A) (s : Sub A B) :
    Ready D k n R B := by
  induction n generalizing R A B with
  | zero =>
    refine ⟨p.1,?_⟩
    intro f a x m
    obtain ⟨y,r,e⟩ := p.2 _ a _ m
    exact ⟨y,s y r,e⟩
  | succ n ih =>
    obtain ⟨t,a,b⟩ := p
    exact ⟨t,ih a (fun x m => Or.imp_left (s x) m),b⟩

theorem promote (l : Local D k R) (p : Find D (n+1) R) : Ready D k (n+1) R A := by
  induction n generalizing R A with
  | zero => exact extraSeen (l R (fun _ a => a) p) (fun _ a => False.elim a)
  | succ n ih =>
    obtain ⟨t,a,b⟩ := p
    exact ⟨t,ih (fun S s => l S (fun x r => (s x r).1)) a,b⟩

theorem universal (v0 : L) (varied : Variety L)
    (proper : ∀ f, R f → f≠nilMask) (gap : Hard k R) :
    Local D k R ↔ ∀ S, (∀ f, S f → R f) → ∀ t,
      ((∃ tree : Query P C L (t+2), ExactD D k (withNone S) tree) ↔ Find D (t+1) S) := by
  constructor
  · intro l S s t
    rw [exactCondition v0 varied (fun x m => proper x (s x m))
      (fun i j a b => gap i j (s i a) (s j b))]
    exact ⟨forget,promote (fun U u => l U (fun x m => s x (u x m)))⟩
  · intro a S s p
    exact (exactCondition v0 varied (fun x m => proper x (s x m))
      (fun i j m b => gap i j (s i m) (s j b))).mp ((a S s 0).mpr p)

/-- Distinct errors on failed worlds stay distinct when a successful
    test is enlarged to a possible survivor's full live set. -/
def Refines (D : Signal P C) (R : Family P) :=
  ∀ t f g h, R f → R g → R h → Clear t f → ¬Clear t g → ¬Clear t h →
    D (live f) g=D (live f) h → D t g=D t h

theorem localOfRefines (r : Refines D R) : Local D k R := by
  intro S s h
  obtain ⟨t,a,b⟩ := h
  by_cases z : ∃ f, yes S t f
  · obtain ⟨f,m⟩ := z
    have eq : ∀ i, yes S (live f) i → i=f :=
      fun i v => a i f ⟨v.1,fun x u => v.2 x (m.2 x u)⟩ m
    have fail : ∀ i, S i → ¬Clear (live f) i → ¬Clear t i := by
      intro i x bad ok
      cases a i f ⟨x,ok⟩ m
      exact bad (fun _ h => h)
    refine ⟨live f,⟨fun i j x y => (eq i x).trans (eq j y).symm,?_⟩,?_⟩
    · intro i x p v
      cases eq i x
      exact ⟨p,.inr v,rfl⟩
    · intro c i j x y
      have fi := fail i x.1 x.2.1
      have fj := fail j y.1 y.2.1
      have e := r t f i j (s f m.1) (s i x.1) (s j y.1) m.2 fi fj
        (x.2.2.trans y.2.2.symm)
      exact b (D t j) i j ⟨x.1,fi,e⟩ ⟨y.1,fj,rfl⟩
  · exact ⟨t,⟨a,fun i x => False.elim (z ⟨i,x⟩)⟩,b⟩

theorem stable (c : Mask P → C) : Local (fun _ f => c f) k R :=
  localOfRefines (fun _ _ _ _ _ _ _ _ _ _ e => e)

#print axioms universal
#print axioms localOfRefines
#print axioms stable
end Diagnostic
