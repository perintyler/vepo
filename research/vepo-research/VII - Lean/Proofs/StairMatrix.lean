import StairCover
namespace Staircase
variable {X Y : Type} {xs : List X} {ys : List Y} {a : X → Nat} {b : Y → Nat}
variable {x : X} {y : Y} {k j d : Nat}

open Shared.Profiles.Linear

abbrev Matrix (X Y : Type) := X → Y → Rat

def cost (xs : List X) (ys : List Y) (M : Matrix X Y) (k : Nat) :=
  ∃ fs : List (Feature X), fs.length≤k ∧
    ∀ y∈ys, ∃ g, Span fs g ∧ ∀ x∈xs, g x=M x y

def bounded (a : X → Nat) (b : Y → Nat) (xs : List X) (ys : List Y) (d : Nat) (M : Matrix X Y) :=
  ∀ x∈xs, ∀ y∈ys, d<a x+b y → M x y=0

variable {M : Matrix X Y} {fs : List (Feature X)}
open scoped Classical

noncomputable def unit (x : X) : Feature X := fun z => if z=x then 1 else 0

theorem supported {us : List X} (f : Feature X)
    (p : ∀ x∈us, unit x∈fs) (h : ∀ x, x∉us → f x=0) : Span fs f := by
  induction us generalizing f with
  | nil =>
    rw [show f=(fun _ => 0) from funext fun x => h x (by simp)]
    exact .zero
  | cons x us ih =>
    let g (z : X) := if z=x then (0:Rat) else f z
    have l : Span fs g := ih g (fun y m => p _ (by simp [m])) (by
      intro z w
      by_cases q : z=x
      · simp [g,q]
      simp [g,q,h z (by simp [q,w])])
    have e : f=(fun z => f x * unit x z + g z) := by
      funext z
      by_cases q : z=x
      · simp [q,unit,g,Rat.mul_one,Rat.add_zero]
      simp [q,unit,g,Rat.mul_zero,Rat.zero_add]
    exact e.symm ▸ Span.add (Span.scale (f x) (.feature (p _ (by simp)))) l

theorem coverCost (h : bounded a b xs ys d M) (j : Nat) :
    cost xs ys M (rows a xs j+cols b ys d j) := by
  let us := xs.filter (fun x => decide (a x<j))
  let vs := ys.filter (fun y => decide (j+b y≤d))
  let fs := us.map unit ++ vs.map (fun y x => M x y)
  refine ⟨fs,by simp [fs,us,vs,rows,cols,List.countP_eq_length_filter],?_⟩
  intro y m
  by_cases v : j+b y≤d
  · have o : y∈vs := List.mem_filter.mpr ⟨m,decide_eq_true v⟩
    exact ⟨_,.feature (List.mem_append_right _ (List.mem_map.mpr ⟨_,o,rfl⟩)),fun _ _ => rfl⟩
  let g (x : X) := if x∈us then M x y else 0
  have s : Span fs g := supported (us:=us) g
    (fun x n => List.mem_append_left _ (List.mem_map_of_mem n)) (fun x n => by simp [g,n])
  refine ⟨g,s,?_⟩
  intro x n
  by_cases c : a x<j
  · simp [g,us,c,n]
  simp [g,us,c,h x n y m (by omega)]

theorem minimumAt (f : Nat → Nat) (d : Nat) :
    ∃ j, j≤d ∧ minThrough f d=f j := by
  induction d with
  | zero => exact ⟨0,Nat.le_refl _,rfl⟩
  | succ d ih =>
    obtain ⟨j,p,e⟩ := ih
    rw [minThrough,e]
    by_cases v : f j≤f (d+1)
    · exact ⟨j,by omega,Nat.min_eq_left v⟩
    exact ⟨_,Nat.le_refl _,Nat.min_eq_right (by omega)⟩

theorem upper (h : bounded a b xs ys d M) : cost xs ys M (price a b xs ys d) := by
  obtain ⟨j,_,e⟩ := minimumAt (fun i => rows a xs i+cols b ys d i) (d+1)
  rw [price,e]
  exact coverCost h j

#print axioms upper
end Staircase
