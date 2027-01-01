import DuplicateLaw
import Tie
namespace Envelope
namespace Copies
open Tie

def triangle : Row := fun x c n => face x ∧
  ((c=x ∧ n=0) ∨ (c=0 ∧ n=if x=3 then 1 else 5) ∨
    (c=1 ∧ n=3) ∨ (c=2 ∧ n=if x=3 then 6 else 1))

theorem triangleUnit : UnitRows face triangle := by
  refine ⟨fun _ h => ⟨h,.inl ⟨rfl,rfl⟩⟩,?_⟩
  rintro x c ⟨rfl|rfl,h⟩ <;> simp at h <;> omega

theorem target {w : Word} (h : Over face w) (a : Picks triangle w 1) :
    w.count 3 < w.count 4 ∧ 2*w.count 4 ≤ 3*w.count 3 := by
  have zero {n} : Sum triangle w 0 n ↔ n=line 1 5 w := by
    apply linear _ h
    rintro x k (rfl|rfl) <;> simp [triangle,face]
  have one {n} : Sum triangle w 1 n ↔ n=line 3 3 w := by
    apply linear _ h
    rintro x k (rfl|rfl) <;> simp [triangle,face]
  have two {n} : Sum triangle w 2 n ↔ n=line 6 1 w := by
    apply linear _ h
    rintro x k (rfl|rfl) <;> simp [triangle,face]
  obtain ⟨_,n,s,t⟩ := a
  have z := t _ _ (zero.mpr rfl)
  have y := t _ _ (two.mpr rfl)
  have e := one.mp s
  unfold Before line at *
  omega

theorem prescribed :
    Picks triangle [3,4,4] 2 ∧ Picks triangle ([3,4,4]++[3,4]) 1 ∧
      ∀ x ∈ ([3,4,4] : Word), ∀ k, ¬ Picks triangle ([3,4,4]++List.replicate k x) 1 := by
  refine ⟨⟨by decide,8,?_,?_⟩,⟨by decide,15,?_,?_⟩,?_⟩
  · exact ⟨6,2,by simp [triangle,face],⟨1,1,by simp [triangle,face],
      ⟨1,0,by simp [triangle,face],rfl,rfl⟩,rfl⟩,rfl⟩
  · intro c n h
    simp [Sum,triangle,face] at h
    unfold Before
    omega
  · apply (linear (u:=3) (v:=3) (by
      rintro x k (rfl|rfl) <;> simp [triangle,face]) (by simp [Over,face])).mpr
    decide
  · intro c n h
    simp [Sum,triangle,face] at h
    unfold Before
    omega
  intro x a k p
  have z := target (by
    intro y h
    have s : List.replicate k x ⊆ [3,4,4] := repeats a
    have m := (List.mem_append.mp h).elim id (fun z => s z)
    simpa [face] using m) p
  simp at a
  rcases a with rfl|rfl <;> simp [List.count_replicate] at z <;> omega

#print axioms prescribed
end Copies
end Envelope
