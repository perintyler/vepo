import Shift
import Alias
namespace Receipts
namespace Policy
open Shared Binary
variable {P K : Type} {R : Family P} {n : Nat}

theorem leaves (h : Identify n R) :
    ∃ fs : List (Mask P), fs.length ≤ 2^n ∧ ∀ f, R f → f ∈ fs := by
  induction n generalizing R with
  | zero =>
    by_cases a : ∃ f, R f
    · obtain ⟨f,r⟩ := a
      exact ⟨[f],by simp,fun g b => List.mem_singleton.mpr (h g f b r)⟩
    · exact ⟨[],by simp,fun f b => False.elim (a ⟨f,b⟩)⟩
  | succ n ih =>
    obtain ⟨t,l,r⟩ := h
    obtain ⟨xs,b,u⟩ := ih l
    obtain ⟨ys,c,v⟩ := ih r
    refine ⟨xs++ys,by rw [List.length_append,Nat.pow_succ]; omega,fun f s => ?_⟩
    by_cases a : Clear t f
    · exact List.mem_append_left _ (u f ⟨s,a⟩)
    · exact List.mem_append_right _ (v f ⟨s,a⟩)

def outages : Family P := fun f => ∃ x, f=loss x

theorem singletonGap : Gap (id : P → P) outages := by
  rw [distinctKeys]
  rintro _ _ ⟨x,rfl⟩ ⟨y,rfl⟩ ne sub
  have e : y=x := sub y rfl
  exact ne (congrArg loss e.symm)

theorem singletonFamily : (withNone outages : Family P) = Receipts.single := by
  funext f
  apply propext
  exact or_comm

theorem countLimit {t} (hn : 0 < n) (h : Identify t (outages (P:=Path n))) :
    2^n-2 ≤ 2^t := by
  classical
  obtain ⟨fs,b,c⟩ := leaves h
  let name (f : Mask (Path n)) : Word n :=
    if a : ∃ x, f=loss x then (Classical.choose a).val else fun _ => false
  have e (x : Path n) : name (loss x) = x.val := by
    have a : ∃ y, loss x=loss y := ⟨x,rfl⟩
    have z : x=Classical.choose a := by
      change loss (Classical.choose a) x
      rw [← Classical.choose_spec a]
      exact rfl
    simp only [name,dite_eq_left a]
    exact congrArg Subtype.val z.symm
  have sub : usable n ⊆ fs.map name := by
    intro w m
    let x : Path n := ⟨w,((capacity hn).2.2 w).mp m⟩
    exact List.mem_map.mpr ⟨loss x,c _ ⟨x,rfl⟩,e x⟩
  have l := (capacity hn).1.length_le_of_subset sub
  rw [(capacity hn).2.1,List.length_map] at l
  omega

theorem lower (n : Nat) (a : 2 ≤ n) :
    ¬ Identify n (outages (P:=Path (n+1))) := by
  intro s
  have l := countLimit (by omega) s
  have b : 4 ≤ 2^n := Nat.pow_le_pow_right (show 0 < (2 : Nat) by decide) a
  rw [Nat.pow_succ] at l
  omega

theorem multi (n : Nat) (a : 2 ≤ n) : ¬ one (outages (P:=Path (n+1))) := by
  intro s
  have h := countLimit (n:=n+1) (by omega) (t:=0) s
  have b : 4 ≤ 2^n := Nat.pow_le_pow_right (show 0 < (2 : Nat) by decide) a
  rw [Nat.pow_succ] at h
  omega

def Can (key : P → K) (b : Nat) := ∃ tree : Tree P b, Exact Receipts.single key tree

theorem splitCosts (n : Nat) (a : 2 ≤ n) :
    let P := Path (n+1)
    (Identify (n+1) (outages (P:=P)) ∧ ¬ Identify n (outages (P:=P))) ∧
    (Can (orbit (n:=n+1)) (n+1) ∧ ¬ Can (orbit (n:=n+1)) n) ∧
    (Can (id : P → P) (n+2) ∧ ¬ Can (id : P → P) (n+1)) := by
  have ok : Can (orbit (n:=n+1)) (n+1) := ⟨_,attain (by omega)⟩
  have drop {t} (h : Can (orbit (n:=n+1)) t) : Identify t (outages (P:=Path (n+1))) :=
    knows (restrict (equivalence.mp h) (S:=outages) (B:=nilMask)
      (fun _ s => Or.inr s) (fun _ m => m))
  have indep (k : Nat) :
      Can (id : Path (n+1) → Path (n+1)) (k+1) ↔
        Identify k (outages (P:=Path (n+1))) := by
    unfold Can
    rw [← singletonFamily]
    exact shift (multi n a) singletonGap
  exact ⟨⟨drop ok,lower n a⟩,⟨ok,fun h => lower n a (drop h)⟩,
    (indep _).mpr (drop ok),fun h => lower n a ((indep _).mp h)⟩

#print axioms splitCosts
end Policy
end Receipts
