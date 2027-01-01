import CubeFive
namespace Comparator
namespace Search
namespace Padding
open Transcript
variable {X Y Q R : Type} {k n e : Nat}

abbrev Oracle (X Q : Type) := X → Q → Bool

def wins (p : Oracle X Q) (t : Tree Q Bool X) (k : Nat) :=
  ∀ x, readout (p x) t=x ∧ (trace (p x) t).length≤k

def can (p : Oracle X Q) (k : Nat) := ∃ t, wins p t k

def both (p : Oracle X Q) (f : Oracle Y R) : Oracle (X × Y) (Q × R) :=
  fun x q => p x.1 q.1 && f x.2 q.2

def extendsRow (p : Oracle X Q) (x z : X) := ∀ q, p x q=true → p z q=true

def excludes (p : Oracle X Q) (x : X) (qs : List Q) :=
  (∀ q∈qs, p x q=false) ∧
  ∀ z, extendsRow p x z → (∀ q∈qs, p z q=false) → x=z

def costs (p : Oracle X Q) (x : X) (n : Nat) :=
  ∀ qs, excludes p x qs → n≤qs.length

def failed (p : Oracle X Q) (x : X) (qs : List (Q × R)) :=
  (qs.filter (fun q => !(p x q.1))).map Prod.fst

theorem certificate {p : Oracle X Q} {f : Oracle Y R} {t : Tree (Q × R) Bool (X × Y)}
    (h : wins (both p f) t k) (x : X) (y : Y) :
    excludes p x (failed p x (trace (both p f (x,y)) t)) := by
  constructor
  · intro q m
    obtain ⟨i,a,rfl⟩ := List.mem_map.mp m
    simpa using (List.mem_filter.mp a).2
  intro z u d
  have a : readout (both p f (x,y)) t=readout (both p f (z,y)) t := by
    apply stable
    intro q m
    have e : p x q.1=p z q.1 := by
      cases b : p x q.1 with
      | false => exact (d _ (List.mem_map_of_mem (List.mem_filter.mpr ⟨m,by simp [b]⟩))).symm
      | true => exact (u _ b).symm
    simp [both,e]
  exact congrArg Prod.fst ((h _).1.symm.trans (a.trans (h _).1))

def prune (p : Oracle X Q) (x : X) : Tree (Q × R) Bool (X × Y) → Tree R Bool Y
  | .stop z => .stop z.2
  | .ask q g => if p x q.1 then .ask q.2 (fun r => prune p x (g r))
      else prune p x (g false)

theorem pruneLaw (p : Oracle X Q) (f : Oracle Y R) (x : X) (y : Y)
    (t : Tree (Q × R) Bool (X × Y)) :
    readout (f y) (prune p x t)=(readout (both p f (x,y)) t).2 ∧
    (trace (f y) (prune p x t)).length+
      (failed p x (trace (both p f (x,y)) t)).length=(trace (both p f (x,y)) t).length := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask q g ih =>
    cases a : p x q.1
    · have z := ih false
      simp [prune,readout,trace,both,a,failed] at z ⊢
      exact ⟨z.1,by omega⟩
    have z := ih (f y q.2)
    simp [prune,readout,trace,both,a,failed] at z ⊢
    exact ⟨z.1,by omega⟩

#print axioms certificate
#print axioms pruneLaw
end Padding
end Search
end Comparator
