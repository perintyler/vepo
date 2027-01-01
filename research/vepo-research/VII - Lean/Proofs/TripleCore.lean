import TripleLayers
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

namespace Repair
variable {g : SetList → Bool} {xs : SetList}

def Mono (g : SetList → Bool) := ∀ ⦃D A : SetList⦄, D⊆A → g D=true → g A=true

theorem mono (ls : List (List File)) : Mono (passes ls) := by
  intro D A s p
  rw [passesLaw] at p ⊢
  intro fs m
  apply (balance _).mp
  obtain ⟨v,c⟩ := (balance _).mpr (p fs m)
  exact ⟨v,fun i j b e => c i j b ⟨fun h => e.1 (s h),fun h => e.2.1 (s h),e.2.2⟩⟩

def grow (g : SetList → Bool) : SetList → SetList → SetList
  | [], D => D
  | i::is, D => grow g is (if g (i::D) then D else i::D)

theorem maximal (h : Mono g) (p : g D=false) (xs : SetList) :
    let z := grow g xs D
    D⊆z ∧ g z=false ∧ ∀ i∈xs, i∉z → g (i::z)=true := by
  induction xs generalizing D with
  | nil => exact ⟨List.Subset.refl _,p,by simp⟩
  | cons i xs ih =>
    dsimp only [grow]
    cases b : g (i::D)
    · obtain ⟨s,m,q⟩ := ih b
      refine ⟨fun _ a => s (List.mem_cons_of_mem _ a),m,fun j e n => ?_⟩
      rcases List.mem_cons.mp e with rfl|e
      · exact (n (s List.mem_cons_self)).elim
      exact q _ e n
    obtain ⟨s,m,q⟩ := ih p
    refine ⟨s,m,fun j e n => ?_⟩
    rcases List.mem_cons.mp e with rfl|e
    · exact h (List.cons_subset.mpr ⟨List.mem_cons_self,fun _ u =>
        List.mem_cons_of_mem _ (s u)⟩) b
    exact q _ e n

def core (g : SetList → Bool) (us D : SetList) :=
  us.eraseDups.filter (· ∉ grow g us D)

theorem coreLaw : i∈core g us D ↔ i∈us ∧ i∉grow g us D := by
  simp [core]

theorem unavoidable (h : Mono g) (p : g D=false) (a : A⊆us) (u : g A=true) :
    ∃ i∈core g us D, i∈A := by
  apply Classical.byContradiction
  intro m
  have s : A⊆grow g us D := fun i b => Classical.byContradiction
    (fun e => m ⟨i,coreLaw.mpr ⟨a b,e⟩,b⟩)
  have := h s u
  rw [(maximal h p us).2.1] at this
  contradiction

theorem necessaryLabel (h : Mono g) (p : g D=false) (a : D⊆us)
    (e : i∈core g us D) :
    ∃ A, D⊆A ∧ A⊆us ∧ g A=true ∧ ∀ j∈core g us D, j∈A → j=i := by
  have s : ∀ xs : SetList, xs⊆us → ∀ B, B⊆us → grow g xs B⊆us := by
    intro xs
    induction xs with
    | nil => exact fun _ _ b => b
    | cons j js ih =>
      intro u B m
      rw [grow]
      apply ih (fun _ b => u (List.mem_cons_of_mem _ b))
      split
      · exact m
      exact List.cons_subset.mpr ⟨u List.mem_cons_self,m⟩
  obtain ⟨m,n⟩ := coreLaw.mp e
  obtain ⟨u,_,r⟩ := maximal h p us
  refine ⟨i::grow g us D,fun _ l => List.mem_cons_of_mem _ (u l),
    List.cons_subset.mpr ⟨m,s _ (List.Subset.refl _) D a⟩,r i m n,?_⟩
  exact fun j w b => (List.mem_cons.mp b).resolve_right (coreLaw.mp w).2

#print axioms unavoidable
#print axioms necessaryLabel
end Repair
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
