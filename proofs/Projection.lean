import MenuLaw
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}

def Views (I A : Type) (k : Nat) : Family (I → A) := fun q =>
  ∃ js : List I, js.length≤k ∧ ∃ t, q=fun x => js.map x=t

def Local (D : Mask (I → A)) (k : Nat) (q : Mask (I → A)) :=
  ∀ x, D x → q x → ∃ js : List I, js.length≤k ∧
    ∀ y, D y → (∀ i∈js, x i=y i) → q y

def Pass (S : Mask (I → A)) (js : List I) (p : List A → Prop) :=
  ∀ x, S x → p (js.map x)

theorem unitView : Views I A k (fun _ => True) :=
  ⟨[],by simp,[],by simp⟩

theorem tuple {S T : Mask (I → A)} :
    Equal (Views I A k) S T ↔ ∀ js : List I, js.length≤k → ∀ p, Pass S js p ↔ Pass T js p := by
  have dir {U W : Mask (I → A)} (e : Equal (Views I A k) U W)
      (js : List I) (h : js.length≤k) (p) (a : Pass U js p) : Pass W js p := by
    intro y m
    obtain ⟨x,u,z⟩ := (e _ ⟨js,h,js.map y,rfl⟩).mpr ⟨y,m,rfl⟩
    exact (show js.map x=js.map y from z) ▸ a x u
  constructor
  · intro h js r p
    exact ⟨dir h js r p,dir (fun f a => (h f a).symm) js r p⟩
  · rintro h _ ⟨js,r,t,rfl⟩
    have e := h js r (fun v => v≠t)
    unfold Pass at e
    unfold Hit
    grind

theorem cylinders {D q : Mask (I → A)} :
    Local D k q ↔ Force D (Views I A k) q := by
  constructor
  · intro h x dx qx
    obtain ⟨js,r,z⟩ := h x dx qx
    refine ⟨_,⟨js,r,js.map x,rfl⟩,rfl,?_⟩
    exact fun y dy e => z y dy (List.map_eq_map_iff.mp (Eq.symm e))
  · intro h x dx qx
    obtain ⟨_,⟨js,r,t,rfl⟩,a,b⟩ := h x dx qx
    exact ⟨js,r,fun y dy e => b y dy ((List.map_eq_map_iff.mpr e).symm.trans a)⟩

def lists (is : List I) : Nat → List (List I)
  | 0 => [[]]
  | n+1 => [] :: is.flatMap fun i => (lists is n).map (i :: ·)

theorem listed {is : List I} (all : ∀ i, i∈is) {js : List I} (r : js.length≤k) :
    js ∈ lists is k := by
  induction k generalizing js with
  | zero => simp [lists,show js=[] by simpa using r]
  | succ n ih =>
    cases js with
    | nil => simp [lists]
    | cons j js =>
      exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr ⟨j,all j,
        List.mem_map.mpr ⟨js,ih (by simpa using r),rfl⟩⟩)

theorem finiteCoordinates {is : List I} (all : ∀ i, i∈is) {D q : Mask (I → A)} :
    Safe (Domain D) (Views I A k) q ↔ Local D k q := by
  rw [guardLaw unitView]
  refine ⟨?_,fun h => weaken (cylinders.mp h)⟩
  intro g x dx qx
  apply Classical.byContradiction
  intro no
  have fail (js : List I) : ∃ y, js.length≤k →
      D y ∧ (∀ i∈js, x i=y i) ∧ ¬q y := by
    by_cases b : js.length≤k
    · apply Classical.byContradiction
      intro z
      exact no ⟨js,b,fun y dy eq => Classical.byContradiction
        (fun c => z ⟨y,fun _ => ⟨dy,eq,c⟩⟩)⟩
    · exact ⟨x,fun e => False.elim (b e)⟩
  let pick (js : List I) := Classical.choose (fail js)
  obtain ⟨_,⟨js,l,t,rfl⟩,e,a⟩ := g x dx qx ((lists is k).map pick)
  obtain ⟨b,c,d⟩ := Classical.choose_spec (fail js) l
  exact d (a (pick js) (List.mem_map.mpr ⟨js,listed all l,rfl⟩) b
    ((List.map_eq_map_iff.mpr c).symm.trans e))

#print axioms tuple
#print axioms finiteCoordinates
end Menus
