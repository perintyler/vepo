import TagPairs
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def allWords (n : Nat) := cube (bits n)

theorem allLaw : w∈allWords n ↔ w.length=n := by
  rw [allWords,cubeLaw]
  induction n generalizing w with
  | zero => cases w <;> simp [bits,Below]
  | succ n ih =>
    rw [show bits (n+1)=true::bits n from List.replicate_succ]
    cases w <;> simp [Below,ih]

theorem maskHits (h : v.length=n) :
    hits (allWords n) (fun w => Below w v)=↑(2^(v.count true) : Nat) := by
  unfold hits
  rw [← cubeSize]
  apply congrArg Int.ofNat
  apply cardinal (List.Pairwise.filter _ (separateBits _)) (separateBits _)
  intro w
  simp only [List.mem_filter,decide_eq_true_eq,cubeLaw]
  exact ⟨And.right,fun a => ⟨cubeLaw.mp (allLaw.mpr ((belowSize a).trans h)),a⟩⟩

theorem meetBelow (e : u.length=v.length) :
    Below w (meet u v) ↔ Below w u ∧ Below w v := by
  simp only [←cubeLaw,meetLaw e]

theorem meetSize (e : u.length=v.length) : (meet u v).length=u.length := by
  induction u generalizing v with
  | nil => rfl
  | cons x u ih =>
    cases v with
    | nil => simp at e
    | cons b v => exact congrArg Nat.succ (ih (by simpa using e))

theorem pairHits (h : u.length=n) (e : v.length=n) :
    hits (allWords n) (fun w => Below w u ∧ Below w v)=↑(2^((meet u v).count true) : Nat) := by
  have y := h.trans e.symm
  simp only [←meetBelow y]
  exact maskHits ((meetSize y).trans h)

theorem bottom (h : u.count true=0) : u=pad u.length := by
  induction u with
  | nil => rfl
  | cons b u ih =>
    cases b
    · have e := ih (by simpa using h)
      exact congrArg (false::·) e
    simp at h

theorem zeroBelow (h : n=u.length) : Below (pad n) u := by
  subst n
  induction u with
  | nil => trivial
  | cons x u ih => exact ⟨by simp,ih⟩

theorem together (h : u.length=n) (e : v.length=n) (z : (meet u v).count true=0) :
    Below w u ∧ Below w v ↔ w=pad n := by
  have y := h.trans e.symm
  rw [←meetBelow y,bottom z,meetSize y,h,onlyZero]

#print axioms pairHits
end Tags
end EndTrim
