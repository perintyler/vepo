import Footprints
namespace Groups
namespace Footprints
open Shared Receipts Receipts.Policy
variable {G X : Type} {g : G} {a : List X} {R : Family (G × X)} {xs ys zs : List Nat}
  {t : Mask (G × X)}

theorem allYes (h : ∀ x ∈ a, Clear t (lossAt g x)) :
    yes (plus g a R) t = plus g a (yes R t) ∧ no (plus g a R) t = no R t := by
  constructor <;> funext f <;> apply propext <;> simp only [yes,no,plus] <;> grind

theorem allNo (h : ∀ x ∈ a, ¬ Clear t (lossAt g x)) :
    yes (plus g a R) t = yes R t ∧ no (plus g a R) t = plus g a (no R t) := by
  constructor <;> funext f <;> apply propext <;> simp only [yes,no,plus] <;> grind

theorem oneYes {x : X} [DecidableEq X] (nd : a.Nodup) (m : x ∈ a)
    (h : ∀ y ∈ a, Clear t (lossAt g y) ↔ y=x) :
    yes (plus g a R) t = plus g [x] (yes R t) ∧
      no (plus g a R) t = plus g (a.erase x) (no R t) := by
  constructor <;> funext f <;> apply propext <;>
    simp only [yes,no,plus,nd.mem_erase_iff,List.mem_singleton] <;> grind

theorem fromTest (p : Shape xs R) (t : Mask (G × X)) :
    ∃ ys zs, Cut xs ys zs ∧ Shape ys (yes R t) ∧ Shape zs (no R t) := by
  classical
  induction p with
  | nil =>
    have y : yes (fun _ => False) t = fun _ => False := by funext; simp [yes]
    have z : no (fun _ => False) t = fun _ => False := by funext; simp [no]
    rw [y,z]
    exact ⟨[],[],.nil,.nil,.nil⟩
  | @cons xs R g a nd f _ ih =>
    obtain ⟨ys,zs,c,l,r⟩ := ih
    have fy : Fresh g (yes R t) := fun _ h => f _ h.1
    have fn : Fresh g (no R t) := fun _ h => f _ h.1
    by_cases good : ∀ x ∈ a, Clear t (lossAt g x)
    · obtain ⟨j,k⟩ := allYes (R:=R) good
      rw [j,k]
      exact ⟨_,_,.left c,.cons g a nd fy l,r⟩
    by_cases any : ∃ x ∈ a, Clear t (lossAt g x)
    · obtain ⟨x,m,u⟩ := any
      have asked : ∃ y, t (g,y) := by
        apply Classical.byContradiction
        exact fun h => good fun _ _ => localClear.mpr fun y e => False.elim (h ⟨y,e⟩)
      obtain ⟨y,e⟩ := asked
      have z : ∀ i ∈ a, Clear t (lossAt g i) ↔ i=x :=
        fun i _ => ⟨fun v => (localClear.mp v y e).symm.trans (localClear.mp u y e),
          by rintro rfl; exact u⟩
      obtain ⟨j,k⟩ := oneYes (R:=R) nd m z
      rw [j,k]
      refine ⟨_,_,?_,.cons g [x] (by simp) fy l,.cons g _ (nd.erase x) fn r⟩
      have eq : a.length = (a.erase x).length+1 := by
        rw [List.length_erase_of_mem m]; have := List.length_pos_of_mem m; omega
      rw [eq]
      exact .peel c
    · obtain ⟨j,k⟩ := allNo (R:=R) (g:=g) (a:=a) (t:=t) (fun i m u => any ⟨i,m,u⟩)
      rw [j,k]
      exact ⟨_,_,.right c,l,.cons g a nd fn r⟩

theorem necessary (two : ∀ x : X, ∃ y, y ≠ x)
    (p : Shape xs R) {n} (s : Identify n R) : Plan n xs := by
  induction n generalizing R xs with
  | zero => exact .stop (few two p s)
  | succ n ih =>
    obtain ⟨t,y,z⟩ := s
    obtain ⟨_,_,q,l,r⟩ := fromTest p t
    exact .ask q (ih l y) (ih r z)

#print axioms necessary
end Footprints
end Groups
