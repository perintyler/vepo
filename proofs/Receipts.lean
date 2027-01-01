import Std
import Shared
namespace Receipts
open Shared
variable {P K Q : Type}

def Clear (t f : Mask P) := ∀ x, t x → ¬ f x
abbrev Reply (P : Type) := Option (P → Bool)

open Classical in
noncomputable def read (key : P → K) (f : Mask P) (v : K → Bool) (t : Mask P) : Reply P :=
  if Clear t f then some (fun x => if t x then v (key x) else false) else none

def Goal (key : P → K) (f : Mask P) (v : K → Bool) (g : Mask P) (w : K → Bool) :=
  f=g ∧ ∀ x, ¬ f x → v (key x) = w (key x)

def Recover (R : Family P) (key : P → K) (tests : Q → Mask P) :=
  ∀ f v g w, R f → R g →
    (∀ q, read key f v (tests q) = read key g w (tests q)) → Goal key f v g w

def Separate (R : Family P) (tests : Q → Mask P) :=
  ∀ f g, R f → R g → (∀ q, Clear (tests q) f ↔ Clear (tests q) g) → f=g

def Covered (key : P → K) (f : Mask P) (tests : Q → Mask P) :=
  ∀ x, ¬ f x → ∃ q, Clear (tests q) f ∧ ∃ y, tests q y ∧ key y=key x

variable {key : P → K} {f g t : Mask P} {v w : K → Bool}

theorem reply :
    read key f v t = read key g w t ↔
      (Clear t f ↔ Clear t g) ∧
      (Clear t f → ∀ y, t y → v (key y) = w (key y)) := by
  unfold read
  by_cases a : Clear t f <;> by_cases b : Clear t g <;> simp [a,b]
  constructor
  · intro h y m
    simpa [m] using congrFun h y
  · intro h
    funext y
    by_cases m : t y
    · simp [m,h _ m]
    · simp [m]

/- If the label of x is never emitted, change that one key. -/
open Classical in
noncomputable def flip (v : K → Bool) (k : K) := fun i => if i=k then !v i else v i

theorem unseen {x : P} (miss : ¬ (Clear t f ∧ ∃ y, t y ∧ key y=key x)) :
    read key f v t = read key f (flip v (key x)) t := by
  refine reply.mpr ⟨Iff.rfl,fun c y m => ?_⟩
  have ne : key y ≠ key x := fun e => miss ⟨c,y,m,e⟩
  simp [flip,ne]

theorem fixed (R : Family P) (key : P → K) (tests : Q → Mask P) :
    Recover R key tests ↔ Separate R tests ∧ ∀ f, R f → Covered key f tests := by
  constructor
  · intro recov
    constructor
    · intro f g rf rg same
      exact (recov f (fun _ => false) g (fun _ => false) rf rg
        (fun q => reply.mpr ⟨same q,fun _ _ _ => rfl⟩)).1
    · intro f rf x nx
      apply Classical.byContradiction
      intro miss
      have h := (recov f (fun _ => false) f (flip (fun _ => false) (key x)) rf rf
        (fun q => unseen (fun z => miss ⟨q,z⟩))).2 x nx
      simp [flip] at h
  · rintro ⟨sep,cov⟩ f v g w rf rg eq
    refine ⟨sep f g rf rg (fun q => (reply.mp (eq q)).1),fun x nx => ?_⟩
    obtain ⟨q,c,y,m,e⟩ := cov f rf x nx
    rw [← e]
    exact (reply.mp (eq q)).2 c y m

/-- A deterministic adaptive tree. Pad shorter branches by empty tests. -/
inductive Tree (P : Type) : Nat → Type
  | done : Tree P 0
  | ask {n} (t : Mask P) (rest : Reply P → Tree P n) : Tree P (n+1)

noncomputable def run (key : P → K) (f : Mask P) (v : K → Bool) :
    {n : Nat} → Tree P n → List (Reply P)
  | _, .done => []
  | _, .ask t rest =>
    let a := read key f v t
    a :: run key f v (rest a)

noncomputable def route (key : P → K) (f : Mask P) (v : K → Bool) :
    {n : Nat} → Tree P n → List (Mask P)
  | _, .done => []
  | _, .ask t rest => t :: route key f v (rest (read key f v t))

def Exact {n} (R : Family P) (key : P → K) (tree : Tree P n) :=
  ∀ f v g w, R f → R g → run key f v tree = run key g w tree → Goal key f v g w

theorem transcript {n} (tree : Tree P n) :
    run key f v tree = run key g w tree ↔
    ∀ t ∈ route key f v tree, read key f v t = read key g w t := by
  induction tree with
  | done => simp [run,route]
  | ask t rest ih =>
    simp only [run,route,List.cons.injEq,List.forall_mem_cons]
    apply and_congr_right
    intro e
    rw [← e]
    exact ih _

/-- Every adaptive branch must both identify the failure mask and
    expose a representative of each surviving key on that same branch. -/
theorem adaptive {n} (R : Family P) (key : P → K) (tree : Tree P n) :
    Exact R key tree ↔ ∀ f v, R f →
      (∀ g, R g → (∀ t ∈ route key f v tree, Clear t f ↔ Clear t g) → f=g) ∧
      (∀ x, ¬ f x → ∃ t ∈ route key f v tree, Clear t f ∧ ∃ y, t y ∧ key y=key x) := by
  constructor
  · intro h f v rf
    constructor
    · intro g rg same
      exact (h f v g v rf rg ((transcript tree).mpr
        fun t m => reply.mpr ⟨same t m,fun _ _ _ => rfl⟩)).1
    · intro x nx
      apply Classical.byContradiction
      intro miss
      have bad := (h f v f (flip v (key x)) rf rf ((transcript tree).mpr
        fun t m => unseen (fun z => miss ⟨t,m,z⟩))).2 x nx
      simp [flip] at bad
  · intro h f v g w rf rg eq
    have e := (transcript tree).mp eq
    refine ⟨(h f v rf).1 g rg (fun t m => (reply.mp (e t m)).1),fun x nx => ?_⟩
    obtain ⟨t,m,c,y,p,k⟩ := (h f v rf).2 x nx
    rw [← k]
    exact (reply.mp (e t m)).2 c y p

#print axioms fixed
#print axioms adaptive
end Receipts
