import Receipts
namespace Receipts
namespace Policy
open Shared
variable {P K : Type}

def nilMask : Mask P := fun _ => False
def one (R : Family P) := ∀ f g, R f → R g → f=g
def yes (R : Family P) (t : Mask P) : Family P := fun f => R f ∧ Clear t f
def no (R : Family P) (t : Mask P) : Family P := fun f => R f ∧ ¬ Clear t f
def add (A t : Mask P) : Mask P := fun x => A x ∨ t x
def seen (key : P → K) (A : Mask P) (x : P) := ∃ y, A y ∧ key y=key x
def paid (key : P → K) (A f : Mask P) := ∀ x, ¬ f x → seen key A x

def Identify : Nat → Family P → Prop
  | 0, R => one R
  | n+1, R => ∃ t, Identify n (yes R t) ∧ Identify n (no R t)

def Solve (key : P → K) : Nat → Family P → Mask P → Prop
  | 0, R, A => one R ∧ ∀ f, R f → paid key A f
  | n+1, R, A => ∃ t, Solve key n (yes R t) (add A t) ∧ Solve key n (no R t) A

def Works (key : P → K) (R : Family P) (A : Mask P) (v : K → Bool)
    {n} (tree : Tree P n) :=
  ∀ f, R f →
    (∀ g, R g → (∀ t ∈ route key f v tree, Clear t f ↔ Clear t g) → f=g) ∧
    (∀ x, ¬ f x → seen key A x ∨
      ∃ t ∈ route key f v tree, Clear t f ∧ ∃ y, t y ∧ key y=key x)

variable {key : P → K} {R : Family P} {A t f : Mask P} {n : Nat} {v : K → Bool}

theorem exactWorks (tree : Tree P n) :
    Exact R key tree ↔ ∀ v, Works key R nilMask v tree := by
  rw [adaptive]
  simp only [Works,seen,nilMask,false_and,exists_false,false_or]
  exact forall_comm

theorem terminal : Works key R A v .done ↔ Solve key 0 R A := by
  simp [Works,Solve,route,paid,one]

  grind

open Classical in
noncomputable def hit (key : P → K) (v : K → Bool) (t : Mask P) : Reply P :=
  some (fun x => if t x then v (key x) else false)

theorem step (rest : Reply P → Tree P n) :
    Works key R A v (.ask t rest) ↔
      Works key (yes R t) (add A t) v (rest (hit key v t)) ∧
      Works key (no R t) A v (rest none) := by
  classical
  have good : ∀ f, Clear t f → read key f v t = hit key v t :=
    fun _ h => by simp [read,h,hit]
  have bad : ∀ f, ¬ Clear t f → read key f v t = none :=
    fun _ h => by simp [read,h]
  constructor
  · intro a
    constructor
    · rintro f ⟨r,h⟩
      have b := a f r
      simp only [route,good f h,List.forall_mem_cons] at b
      refine ⟨fun g s e => b.1 g s.1 ⟨iff_of_true h s.2,e⟩,fun x u => ?_⟩
      rcases b.2 x u with ⟨y,j,z⟩|⟨k,m,c,y,j,z⟩
      · exact Or.inl ⟨y,Or.inl j,z⟩
      rcases List.mem_cons.mp m with rfl|m
      · exact Or.inl ⟨y,Or.inr j,z⟩
      · exact Or.inr ⟨k,m,c,y,j,z⟩
    · rintro f ⟨r,h⟩
      have b := a f r
      simp only [route,bad f h,List.forall_mem_cons] at b
      refine ⟨fun g s e => b.1 g s.1 ⟨iff_of_false h s.2,e⟩,fun x u => ?_⟩
      rcases b.2 x u with j|⟨k,m,c,z⟩
      · exact Or.inl j
      rcases List.mem_cons.mp m with rfl|m
      · contradiction
      · exact Or.inr ⟨k,m,c,z⟩
  · rintro ⟨a,b⟩ f r
    by_cases h : Clear t f
    · have j := a f ⟨r,h⟩
      simp only [route,good f h,List.forall_mem_cons]
      refine ⟨fun g s e => j.1 g ⟨s,e.1.mp h⟩ e.2,fun x u => ?_⟩
      rcases j.2 x u with ⟨y,m,z⟩|⟨k,m,c,z⟩
      · rcases m with v|v
        · exact Or.inl ⟨y,v,z⟩
        · exact Or.inr ⟨t,List.mem_cons_self,h,y,v,z⟩
      · exact Or.inr ⟨k,List.mem_cons_of_mem t m,c,z⟩
    · have j := b f ⟨r,h⟩
      simp only [route,bad f h,List.forall_mem_cons]
      refine ⟨fun g s e => j.1 g ⟨s,fun p => h (e.1.mpr p)⟩ e.2,fun x u => ?_⟩
      rcases j.2 x u with z|⟨k,m,c,z⟩
      · exact Or.inl z
      · exact Or.inr ⟨k,List.mem_cons_of_mem t m,c,z⟩

theorem erasePayload {tree : Tree P n} (h : Works key R A v tree) :
    Solve key n R A := by
  induction tree generalizing R A with
  | done => exact terminal.mp h
  | ask t rest ih =>
    obtain ⟨s,e⟩ := (step rest).mp h
    exact ⟨t,ih _ s,ih _ e⟩

theorem compile (h : Solve key n R A) : ∃ tree : Tree P n, ∀ v, Works key R A v tree := by
  induction n generalizing R A with
  | zero => exact ⟨.done,fun _ => terminal.mpr h⟩
  | succ n ih =>
    obtain ⟨t,s,e⟩ := h
    obtain ⟨l,u⟩ := ih s
    obtain ⟨r,z⟩ := ih e
    exact ⟨.ask t (fun a => if a.isSome then l else r),fun v =>
      (step _).mpr ⟨u v,z v⟩⟩

theorem equivalence :
    (∃ tree : Tree P n, Exact R key tree) ↔ Solve key n R nilMask := by
  constructor
  · rintro ⟨tree,e⟩
    exact erasePayload ((exactWorks tree).mp e (fun _ => false))
  · intro h
    obtain ⟨tree,t⟩ := compile h
    exact ⟨tree,(exactWorks tree).mpr t⟩

#print axioms equivalence
end Policy
end Receipts
