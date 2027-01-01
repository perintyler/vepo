import TripleCore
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

def seek (g : SetList → Bool) (us : SetList) : Nat → SetList → Option SetList
  | 0, D => if g D then some D else none
  | n+1, D => if g D then some D else
      (core g us D).findSome? fun i => seek g us n (i::D)

theorem good (h : Mono g) (a : D⊆us) (q : D.Nodup) (p : seek g us n D=some A) :
    D⊆A ∧ A⊆us ∧ A.Nodup ∧ A.length≤D.length+n ∧ g A=true := by
  induction n generalizing D with
  | zero =>
    rw [seek] at p
    split at p
    · cases p;exact ⟨List.Subset.refl _,a,q,Nat.le_refl _,by assumption⟩
    contradiction
  | succ n ih =>
    rw [seek] at p
    split at p
    · cases p;exact ⟨List.Subset.refl _,a,q,by omega,by assumption⟩
    rename_i e
    obtain ⟨i,m,u⟩ := Adaptive.selected p
    obtain ⟨b,r⟩ := coreLaw.mp m
    have w : i∉D := fun l => r ((maximal h (Bool.eq_false_iff.mpr e) us).1 l)
    obtain ⟨d,l,k,v,z⟩ := ih (List.cons_subset.mpr ⟨b,a⟩) (List.nodup_cons.mpr ⟨w,q⟩) u
    rw [List.length_cons] at v
    exact ⟨fun _ y => d (List.mem_cons_of_mem _ y),l,k,by omega,z⟩

theorem findSome {α β : Type} {l : List α} {i : α} {g : α → Option β}
    (m : i∈l) (p : (g i).isSome=true) : (l.findSome? g).isSome=true := by
  rw [Option.isSome_iff_ne_none,ne_eq,List.findSome?_eq_none_iff]
  exact fun a => Option.isSome_iff_ne_none.mp p (a i m)

theorem enough (h : Mono g) (a : A⊆us) (u : g A=true)
    (s : D⊆A) (q : D.Nodup) (b : A.length≤D.length+n) :
    (seek g us n D).isSome=true := by
  induction n generalizing D with
  | zero =>
    rw [seek]
    cases p : g D
    · obtain ⟨i,m,w⟩ := unavoidable h p a u
      have r : i∉D := fun y => (coreLaw.mp m).2 ((maximal h p us).1 y)
      have t := (List.nodup_cons.mpr ⟨r,q⟩).length_le_of_subset
        (List.cons_subset.mpr ⟨w,s⟩)
      rw [List.length_cons] at t
      omega
    rfl
  | succ n ih =>
    rw [seek]
    cases p : g D
    · obtain ⟨i,m,w⟩ := unavoidable h p a u
      have r : i∉D := fun y => (coreLaw.mp m).2 ((maximal h p us).1 y)
      exact findSome m (ih (List.cons_subset.mpr ⟨w,s⟩)
        (List.nodup_cons.mpr ⟨r,q⟩) (by rw [List.length_cons];omega))
    rfl

#print axioms good
#print axioms enough
end Repair
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
