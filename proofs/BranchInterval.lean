import BranchTradeLaw
namespace Envelope
namespace HistoryBranchLocal
open HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

def EqualOn (f : Pattern n → Word → R) (s t : Pattern n) (ws : List Word) :=
  ∀ w∈ws, f s w=f t w

def Convex (f : Pattern n → Word → R) :=
  ∀ w, Over (HistoryBranchClass.allowed n) w → ∀ s u t, Below s u → Below u t →
    f s w=f t w → f s w=f u w

structure Channel (f : Pattern n → Word → R) : Prop where
  chain : Convex f
  weak : ∀ s t w, answer s w=answer t w → f s w=f t w
  strong : ∀ s t w, f s w=f t w → HistoryBranchRaw.raw s w=HistoryBranchRaw.raw t w

theorem rawConvex (n : Nat) : Convex (n:=n) HistoryBranchRaw.raw := by
  intro w o s u t a b e
  have h := (HistoryBranchRaw.law _ _ o).mp e
  exact (HistoryBranchRaw.law _ _ o).mpr ⟨fun p => antitone b (h.mp p),antitone a⟩

theorem rawChannel (n : Nat) : Channel (n:=n) HistoryBranchRaw.raw :=
  ⟨rawConvex n,fun _ _ _ e => congrArg (fun x => x.2.1) e,fun _ _ _ => id⟩

theorem down (a : Below s t) (p : clean t g=true) : clean s g=true := by
  apply (zeros _ _).mpr
  intro i m
  exact Bool.eq_false_iff.mpr fun b => by
    have := (zeros _ _).mp p i m
    rw [a _ b] at this
    contradiction

theorem jointChannel (n : Nat) : Channel (n:=n) answer := by
  refine ⟨?_,fun _ _ _ => id,fun _ _ _ e => congrArg (fun x => x.2.1) e⟩
  intro w o s u t a b e
  have h := (HistoryBranchJoint.pair _ _ o).mp e
  apply (HistoryBranchJoint.pair _ _ o).mpr
  exact ⟨⟨fun p => antitone b (h.1.mp p),antitone a⟩,
    Bool.eq_iff_iff.mpr ⟨fun p => down b (h.2 ▸ p),down a⟩⟩

def Swap (s t : Pattern n) :=
  (∃ i, s i=true ∧ t i=false) ∧ ∃ j, s j=false ∧ t j=true

def Required (s t : Pattern n) := (∃ i, t=toggled s i) ∨ Swap s t

def NoAlias (f : Pattern n → Word → R) (s : Pattern n) (A : Pattern n → Prop)
    (ws : List Word) := ∀ t, A t → EqualOn f s t ws → t=s

def Adequate (f : Pattern n → Word → R) (s : Pattern n) (A : Pattern n → Prop) :=
  ∀ ws, LegalList n ws → NoAlias f s A ws → Identifies f s ws

#print axioms rawConvex
#print axioms rawChannel
#print axioms down
#print axioms jointChannel
end HistoryBranchLocal
end Envelope
