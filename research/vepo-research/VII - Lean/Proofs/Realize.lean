import RequestCut
import Crossing
namespace Groups
namespace Footprints
open Shared Receipts Receipts.Policy
variable {G X : Type} {g : G} {a : List X} {R : Family (G × X)} {xs ys zs : List Nat}
  {t : Mask (G × X)}

open Classical in
noncomputable def askRow (g : G) (q : Mask X) (t : Mask (G × X)) : Mask (G × X) :=
  fun p => if p.1=g then q p.2 else t p

theorem patch (f : Fresh g R) (q : Mask X) :
    yes R (askRow g q t)=yes R t ∧ no R (askRow g q t)=no R t := by
  have eq : ∀ u, R u → (Clear (askRow g q t) u ↔ Clear t u) := by
    intro u m
    constructor
    · rintro a ⟨i,x⟩ j
      by_cases h : i=g
      · subst i; exact f u m x
      · exact a (i,x) (by simpa [askRow,h] using j)
    · rintro a ⟨i,x⟩ j
      by_cases h : i=g
      · subst i; exact f u m x
      · exact a (i,x) (by simpa [askRow,h] using j)
  constructor <;> funext u <;> apply propext <;> simp only [yes,no] <;> grind

theorem toTest (two : ∀ x : X, ∃ y, y ≠ x) (p : Shape xs R) (s : Cut xs ys zs) :
    ∃ t, Shape ys (yes R t) ∧ Shape zs (no R t) := by
  classical
  induction p generalizing ys zs with
  | nil =>
    cases s
    refine ⟨nilMask,?_⟩
    have y : yes (fun _ => False) (nilMask : Mask (G × X)) = fun _ => False :=
      by funext; simp [yes]
    have z : no (fun _ => False) (nilMask : Mask (G × X)) = fun _ => False :=
      by funext; simp [no]
    rw [y,z]
    exact ⟨.nil,.nil⟩
  | @cons xs R g a nd f _ ih =>
    generalize e : a.length = m at s
    cases s with
    | left c =>
      obtain ⟨t,l,r⟩ := ih c
      let q := (nilMask : Mask X)
      have h : ∀ x ∈ a, Clear (askRow g q t) (lossAt g x) :=
        fun _ _ => localClear.mpr (by simp [askRow,q,nilMask])
      have u := allYes (R:=R) h
      have b := patch (t:=t) f q
      refine ⟨askRow g q t,?_⟩
      rw [u.1,u.2,b.1,b.2,← e]
      exact ⟨.cons g a nd (fun _ v => f _ v.1) l,r⟩
    | right c =>
      obtain ⟨t,l,r⟩ := ih c
      let q : Mask X := fun _ => True
      have h : ∀ x ∈ a, ¬ Clear (askRow g q t) (lossAt g x) := by
        intro x _ u
        obtain ⟨y,z⟩ := two x
        exact z (localClear.mp u y (by simp [askRow,q]))
      have u := allNo (R:=R) h
      have b := patch (t:=t) f q
      refine ⟨askRow g q t,?_⟩
      rw [u.1,u.2,b.1,b.2,← e]
      exact ⟨l,.cons g a nd (fun _ v => f _ v.1) r⟩
    | @peel _ _ _ i c =>
      obtain ⟨t,l,r⟩ := ih c
      obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil a (by intro h; simp [h] at e)
      let q := fun y => y=x
      have h : ∀ y ∈ a, Clear (askRow g q t) (lossAt g y) ↔ y=x := by
        intro y _
        rw [localClear]
        simp [askRow,q,eq_comm]
      have u := oneYes (R:=R) nd m h
      have b := patch (t:=t) f q
      refine ⟨askRow g q t,?_⟩
      have len : (a.erase x).length=i := by rw [List.length_erase_of_mem m]; omega
      rw [u.1,u.2,b.1,b.2,← len]
      exact ⟨.cons g [x] (by simp) (fun _ v => f _ v.1) l,
        .cons g _ (nd.erase x) (fun _ v => f _ v.1) r⟩

theorem sufficient (two : ∀ x : X, ∃ y, y ≠ x)
    (p : Shape xs R) {n} (s : Plan n xs) : Identify n R := by
  induction s generalizing R with
  | stop h => exact small p h
  | ask c _ _ l r =>
    obtain ⟨t,y,z⟩ := toTest two p c
    exact ⟨t,l y,r z⟩

theorem realize (two : ∀ x : X, ∃ y, y ≠ x) (p : Shape xs R) (n : Nat) :
    Identify n R ↔ Plan n xs := ⟨necessary two p,sufficient two p⟩

theorem gap (two : ∀ x : X, ∃ y, y ≠ x) (p : Shape xs R) :
    Gap (id : G × X → G × X) R := by
  rw [distinctKeys]
  have rep : ∀ f, R f → ∃ g x, f=lossAt g x := by
    clear two
    induction p with
    | nil => intro _ z; contradiction
    | cons g _ _ _ _ ih =>
      rintro f (⟨x,_,rfl⟩|h)
      · exact ⟨g,x,rfl⟩
      · exact ih f h
  intro i j a b ne sub
  obtain ⟨g,x,rfl⟩ := rep _ a
  obtain ⟨h,y,rfl⟩ := rep _ b
  obtain ⟨z,n⟩ := two y
  have e := (sub (h,z) ⟨rfl,n⟩).1
  change h=g at e
  subst h
  have : x=y := Classical.byContradiction fun m => (sub (g,x) ⟨rfl,m⟩).2 rfl
  exact ne (congrArg _ this)

theorem acquire (two : ∀ x : X, ∃ y, y ≠ x)
    (p : Shape xs R) (m : 1 < xs.sum) (n : Nat) :
    (∃ tree : Tree (G × X) (n+1), Exact (withNone R) id tree) ↔ Plan n xs := by
  have h : ¬ one R := fun s => Nat.not_le_of_gt m (few two p s)
  exact (shift h (gap two p)).trans (realize two p n)

#print axioms acquire
#print axioms realize
end Footprints
end Groups
