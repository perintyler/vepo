import ClosedOrbit
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

def Events (I A : Type) (k : Nat) : Family (I → A) := fun p =>
  ∃ js : List I, js.length≤k ∧ ∃ q : List A → Prop, p=fun x => q (js.map x)

def Frequency (A : Type) (k : Nat) (ps qs : List (I → I)) :=
  ∀ x, sameAt (Events I A k) (pulls A ps) (pulls A qs) x

def Config (a : A) (k : Nat) (ps qs : List (I → I)) :=
  ∀ x, Sparse a k x → ∀ y, y∈outputs ps x ↔ y∈outputs qs x

theorem narrowPerm (ps : List (I → I)) (k : Nat) :
    Narrow k (Events I A k) (pulls A ps) := by
  rintro f m _ ⟨js,l,q,rfl⟩
  obtain ⟨p,_,rfl⟩ := List.mem_map.mp m
  refine ⟨js.map p,by simpa using l,?_⟩
  intro x y h
  have e := List.map_eq_map_iff.mpr h
  rw [List.map_map,List.map_map] at e
  simp only [e]

variable {ps qs : List (I → I)} {s : Frame I} {a : A}

theorem supports (p : ps≠[]) (q : qs≠[]) (f : Frequency A k ps qs) :
    ∀ x, agrees A k ps qs x := by
  intro x v u
  have w : Events I A k v := by
    obtain ⟨js,b,t,rfl⟩ := u
    exact ⟨js,b,fun y => y=t,rfl⟩
  have e := congrArg (fun n => 0<n) (f x v w)
  simpa [Nat.mul_pos_iff_of_pos_right,List.length_pos_iff,p,q,total,pulls,outputs] using e

theorem configLaw (p : ∀ r∈ps, rearranges s r) (q : ∀ r∈qs, rearranges s r) :
    (∀ x, Sparse a k x → agrees A k ps qs x) ↔ Config a k ps qs :=
  forall_congr' (fun _ => forall_congr' (fun z => identify p q z))

theorem enough (u : ∀ x, Sparse a k x → Flat (outputs ps x))
    (v : ∀ x, Sparse a k x → Flat (outputs qs x))
    (h : Config a k ps qs) : Frequency A k ps qs := by
  apply (sparseLaw a (narrowPerm ps k) (narrowPerm qs k)).mp
  intro x z p _
  have e := flatLaw (u x z) (v x z) (h x z) p
  simpa only [outputs,samples,List.length_map] using e

theorem orbitLaw (a : A) (k : Nat) (p : Closed s ps) (q : Closed s qs) :
    Config a k ps qs ↔ Frequency A k ps qs := by
  refine ⟨enough (fun x _ => flatGroup p x) (fun x _ => flatGroup q x),?_⟩
  intro h
  exact (configLaw p.moves q.moves).mp (fun x _ => supports p.live q.live h x)

theorem fullLaw (a : A) (k : Nat) (p : Closed s ps) (q : Closed s qs) :
    (∀ x, agrees A k ps qs x) ↔ Frequency A k ps qs := by
  refine ⟨?_,supports p.live q.live⟩
  intro h
  apply (orbitLaw a k p q).mp
  exact (configLaw p.moves q.moves).mp (fun x _ => h x)

theorem sparseSupport (a : A) (k : Nat) (p : Closed s ps) (q : Closed s qs) :
    (∀ x, Sparse a k x → agrees A k ps qs x) ↔ ∀ x, agrees A k ps qs x :=
  (configLaw p.moves q.moves).trans ((orbitLaw a k p q).trans (fullLaw a k p q).symm)

#print axioms enough
#print axioms orbitLaw
#print axioms fullLaw
#print axioms sparseSupport
end Orbit
end Menus

