import Words
import Receipts
namespace Receipts
open Shared Binary
variable {P K : Type} {n : Nat}

def clean : Mask P := fun _ => False
def loss (x : P) : Mask P := fun y => y=x
def single : Family P := fun f => f=clean ∨ ∃ x, f=loss x

theorem clearLoss {x : P} {t : Mask P} : Clear t (loss x) ↔ ¬ t x := by
  constructor
  · exact fun h u => h x u rfl
  · rintro h y m e
    exact h ((show y=x from e) ▸ m)

open Classical in
noncomputable def pattern (key : P → K) (f : Mask P) :
    {n : Nat} → Tree P n → Word n
  | _, .done => fun _ => false
  | _, .ask t rest => start (decide (¬ Clear t f))
      (pattern key f (rest (read key f (fun _ => false) t)))

theorem patternEq (key : P → K) (f g : Mask P) (tree : Tree P n)
    (e : pattern key f tree = pattern key g tree) :
    run key f (fun _ => false) tree = run key g (fun _ => false) tree := by
  induction tree with
  | done => rfl
  | ask t rest ih =>
    have stat : Clear t f ↔ Clear t g := by
      have := congrFun e 0
      simpa [pattern,start] using this
    have eq : read key f (fun _ => false) t = read key g (fun _ => false) t :=
      reply.mpr ⟨stat,fun _ _ _ => rfl⟩
    simp only [run,eq]
    apply congrArg (_ :: ·)
    apply ih
    funext i
    have := congrFun e i.succ
    simpa [pattern,start,eq] using this

theorem noLoss (key : P → K) (tree : Tree P n) :
    pattern key clean tree = fun _ => false := by
  induction tree with
  | done => rfl
  | ask t rest ih =>
    have c : Clear t clean := fun _ _ h => h
    funext i
    cases i using Fin.cases <;> simp [pattern,start,c,ih]

theorem erased (key : P → K) (f : Mask P) (tree : Tree P n)
    (e : pattern key f tree = fun _ => true) :
    ∀ t ∈ route key f (fun _ => false) tree, ¬ Clear t f := by
  induction tree with
  | done => simp [route]
  | ask t rest ih =>
    rw [route,List.forall_mem_cons]
    constructor
    · have := congrFun e 0
      simpa [pattern,start] using this
    · apply ih
      funext i
      have := congrFun e i.succ
      simpa [pattern,start] using this

theorem upper (key : P → K) (tree : Tree P n) (ok : Exact single key tree)
    (two : ∀ x : P, ∃ y, y ≠ x) (hn : 0 < n)
    (paths : List P) (nd : paths.Nodup) : paths.length ≤ 2^n-2 := by
  have mix (x : P) : Mixed (pattern key (loss x) tree) := by
    have legal : single (loss x) := Or.inr ⟨x,rfl⟩
    constructor
    · intro e
      have h := patternEq key (loss x) clean tree (e.trans (noLoss key tree).symm)
      have eq := (ok _ _ _ _ legal (Or.inl rfl) h).1
      have : loss x x := rfl
      rw [eq] at this
      exact this
    · intro e
      obtain ⟨y,ne⟩ := two x
      obtain ⟨t,m,c,_⟩ := ((adaptive single key tree).mp ok (loss x)
        (fun _ => false) legal).2 y ne
      exact erased key (loss x) tree e t m c
  apply limit hn (fun x => ⟨_,mix x⟩) _ paths nd
  intro x y eq
  have h := patternEq key (loss x) (loss y) tree (congrArg Subtype.val eq)
  have e := (ok _ _ _ _ (Or.inr ⟨x,rfl⟩) (Or.inr ⟨y,rfl⟩) h).1
  have m : loss x x := rfl
  rw [e] at m
  exact m

#print axioms upper
end Receipts
