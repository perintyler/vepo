import CapPath
namespace Envelope
namespace Capping
open Copies Cells
variable {H G A : Row} {I : Nat → Prop} {w u : Word} {n j d : Nat}
open Winners Edits Duel.Data Atomic
variable {ids ts : Word} {T U V : Table} {B k x : Nat} {C : Nat → Nat → Nat}

def lone (B : Nat) (extra : Bool) : Table := fun _ c =>
  if c = 1 then some B else if c = 0 ∧ extra then some (B+1) else none

theorem original (B : Nat) : Small [3] trio B (lone B false) := by
  intro i c n a
  simp [row,Duel.Data.restrict,lone] at a
  omega

theorem extraSame (B : Nat) : Edits.Same [3] trio (lone B false) (lone B true) := by
  apply law.mpr
  constructor
  · intro i j m l
    simp [Duel.Data.visible] at l
    simp [Reach,row,Duel.Data.restrict,lone,l]
  intro w o l
  have high : Improves (row [3] trio (lone B true)) (row [3] trio (lone B false)) w := by
    intro c n t
    by_cases z : c=0
    · subst c
      have h := (calcSum (T:=lone B true) (a:=B+1) (b:=B+1) (j:=0)
        (fun _ => by simp [lone]) (by decide) o).mp t
      have e : (sides w).1 + (sides w).2 = w.length := by
        clear h t l o
        induction w with
        | nil => rfl
        | cons x w ih => by_cases e : x=3 <;> simp [sides,e] <;> omega
      refine ⟨1,score w B B,(calcSum (a:=B) (b:=B) (fun _ => by simp [lone]) (by decide) o).mpr rfl,
        Or.inl ?_⟩
      simp only [score,Nat.mul_succ] at *
      omega
    exact ⟨c,n,(Cells.sameSum (fun _ _ => by simp [row,Duel.Data.restrict,lone,z])).mp t,
      Or.inr ⟨rfl,Nat.le_refl _⟩⟩
  have low : Improves (row [3] trio (lone B false)) (row [3] trio (lone B true)) w := by
    intro c n t
    refine ⟨c,n,Cells.subSum ?_ t,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
    intro i j m a
    simp [row,Duel.Data.restrict,lone] at *
    grind
  exact fun _ _ => ⟨transfer low high,transfer high low⟩

theorem steals (B : Nat) : ¬ Edits.Same [3] trio (lone B false) (cap B (lone B true)) := by
  intro h
  have e : Best (row [3] trio (lone B false)) [3,3] 1 (B+B) := by
    constructor
    · simp [Sum,row,Duel.Data.restrict,trio,lone]
    intro c m s
    simp [Sum,row,Duel.Data.restrict,trio,lone] at s
    unfold Before
    grind
  have t := ((law.mp h).2 [3,3] (by simp [Over,Duel.Data.visible]) (by decide) _ _).mp e
  have z := t.2 0 (B+B) (by simp [Sum,row,Duel.Data.restrict,trio,cap,clip,lone])
  simp [Before] at z

#print axioms extraSame
#print axioms steals
end Capping
end Envelope
