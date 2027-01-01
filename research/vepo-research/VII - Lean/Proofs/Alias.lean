import Capacity
namespace Receipts
open Shared Binary
variable {n : Nat} {P K : Type}

def mate (x : Path n) : Path n := by
  refine ⟨fun i => !(x.val i),?_,?_⟩
  · intro e
    apply x.property.2
    funext i
    have h := congrFun e i
    simpa using h
  · intro e
    apply x.property.1
    funext i
    have h := congrFun e i
    simpa using h

theorem involution (x : Path n) : mate (mate x) = x := by
  apply Subtype.ext
  funext i
  simp [mate]

def orbit (x : Path n) : Mask (Path n) := fun y => y=x ∨ y=mate x

theorem paired (x y : Path n) :
    orbit x = orbit y ↔ y=x ∨ y=mate x := by
  constructor
  · intro e
    change orbit x y
    rw [e]; exact Or.inl rfl
  · rintro (rfl|rfl)
    · rfl
    · funext i; simp [orbit,involution,or_comm]

theorem distinct (hn : 0 < n) (x : Path n) : mate x ≠ x := by
  intro e
  have := congrFun (congrArg Subtype.val e) ⟨0,hn⟩
  simp [mate] at this

def column (i : Fin n) (x : Path n) := x.val i = true

theorem clearSome (hn : 0 < n) (f : Mask (Path n)) (h : single f) :
    ∃ i, Clear (column i) f := by
  rcases h with rfl|⟨x,rfl⟩
  · exact ⟨⟨0,hn⟩,fun _ _ b => b⟩
  · apply Classical.byContradiction
    intro e
    apply x.property.2
    funext i
    apply Classical.byContradiction
    intro z
    exact e ⟨i,clearLoss.mpr z⟩

theorem pairedRecovery (hn : 0 < n) :
    Recover single (orbit (n:=n)) column := by
  apply (fixed _ _ _).mpr
  constructor
  · have nonzero (x : Path n) : ¬ ∀ i, Clear (column i) (loss x) := by
      intro e
      apply x.property.1
      funext i
      have := clearLoss.mp (e i)
      simpa [column] using this
    rintro f g (rfl|⟨x,rfl⟩) (rfl|⟨y,rfl⟩) h
    · rfl
    · exact False.elim (nonzero y (fun i => (h i).mp (fun _ _ b => b)))
    · exact False.elim (nonzero x (fun i => (h i).mpr (fun _ _ b => b)))
    · apply congrArg loss
      apply Subtype.ext
      funext i
      have z := h i
      simp only [clearLoss,column] at z
      cases e : x.val i <;> cases d : y.val i <;> simp_all
  · intro f legal x _
    obtain ⟨i,c⟩ := clearSome hn f legal
    refine ⟨i,c,?_⟩
    cases e : x.val i with
    | true => exact ⟨x,e,rfl⟩
    | false =>
      exact ⟨mate x,by simp [column,mate,e],((paired x _).mpr (Or.inr rfl)).symm⟩

def batch : {n : Nat} → (Fin n → Mask P) → Tree P n
  | 0, _ => .done
  | _+1, tests => .ask (tests 0) (fun _ => batch (fun i => tests i.succ))

theorem routeBatch (key : P → K) (f : Mask P) (v : K → Bool)
    (tests : Fin n → Mask P) (i : Fin n) :
    tests i ∈ route key f v (batch tests) := by
  induction n with
  | zero => exact Fin.elim0 i
  | succ n ih =>
    rw [batch,route,List.mem_cons]
    cases i using Fin.cases with
    | zero => exact Or.inl rfl
    | succ j => exact Or.inr (ih (fun k => tests k.succ) j)

theorem attain (hn : 0 < n) : Exact single (orbit (n:=n)) (batch column) := by
  intro f v g w rf rg e
  exact pairedRecovery hn f v g w rf rg
    (fun i => (transcript _).mp e _ (routeBatch _ _ _ _ i))

#print axioms paired
#print axioms distinct
#print axioms pairedRecovery
#print axioms attain
end Receipts
