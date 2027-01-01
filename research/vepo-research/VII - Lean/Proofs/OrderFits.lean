import OrderPartition
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def occupied (xs : Word) := xs.filter (fun n => n != 0)
def Leaf (k : Nat) (xs : Word) :=
  (occupied xs).length≤1 ∧ ∀ n∈xs, n≤k+1

inductive Fits : Nat → Word → Prop
  | leaf {k : Nat} {xs : Word} : Leaf k xs → Fits k xs
  | fork {k : Nat} {ys zs : Word} : Fits k ys → Fits k zs → Fits (k+1) (ys++zs)

theorem zeroSkip : finish x (occupied xs)=finish x xs := by
  induction xs generalizing x with
  | nil => rfl
  | cons a xs ih =>
    cases a with
    | zero =>
      simp only [occupied,List.filter_cons] at *
      simpa [finish,advance] using ih (x:=x)
    | succ n =>
      simpa [occupied,finish] using ih (x:=advance x (n+1))

theorem light (l : Leaf k xs) : finish 0 xs≤2^k := by
  rw [←zeroSkip]
  have t := l.1
  cases e : occupied xs with
  | nil => exact Nat.zero_le _
  | cons a ys =>
    rw [e,List.length_cons] at t
    have h : ys=[] := List.eq_nil_of_length_eq_zero (by omega)
    have m : a∈occupied xs := by rw [e];simp
    obtain ⟨p,r⟩ := List.mem_filter.mp m
    have b := l.2 _ p
    subst ys
    change advance 0 a≤2^k
    rw [origin]
    cases a with
    | zero => exact Nat.zero_le _
    | succ n => exact Nat.pow_le_pow_right (by decide) (by omega)

theorem occupiedArea : (occupied xs).length≤mass xs := by
  induction xs with
  | nil => simp [occupied]
  | cons a xs ih =>
    cases a with
    | zero => simpa [mass,occupied,width] using ih
    | succ n =>
      have := Nat.two_pow_pos n
      simp [occupied,mass,width] at ih ⊢
      omega

theorem heavy (u : n∈xs) :
    width n + (occupied xs).length≤mass xs+1 := by
  induction xs with
  | nil => contradiction
  | cons a xs ih =>
    rcases List.mem_cons.mp u with rfl|m
    · have w := occupiedArea (xs:=xs)
      simp only [mass,occupied,List.map_cons,List.sum_cons,List.filter_cons] at *
      split <;> first | omega | (rw [List.length_cons];omega)
    specialize ih m
    cases a with
    | zero => simpa [mass,occupied,width] using ih
    | succ n =>
      have := Nat.two_pow_pos n
      simp [occupied,mass,width] at ih ⊢
      omega

theorem arithmetic : Fits k xs ↔ finish 0 xs≤2^k := by
  constructor
  · intro a
    induction a with
    | leaf l => exact light l
    | fork _ _ p q => exact double p q
  intro h
  induction k generalizing xs with
  | zero =>
    have r := area (xs:=xs) (x:=0)
    rw [Nat.pow_zero] at h
    refine .leaf ⟨Nat.le_trans occupiedArea (by omega),?_⟩
    intro n m
    have b := largest m
    cases n with
    | zero => omega
    | succ n =>
      rw [width] at b
      have := (Nat.pow_le_pow_iff_right (by decide : 1<2)).mp
        (show 2^n≤2^0 by rw [Nat.pow_zero];omega)
      omega
  | succ k ih =>
    by_cases g : ∀ a∈xs, width a≤2^k
    · obtain ⟨ys,zs,rfl,l,r⟩ := partition g (Nat.zero_le _) h
      exact .fork (ih l) (ih r)
    obtain ⟨a,p,w⟩ := by simp only [Classical.not_forall] at g;exact g
    have b := area (xs:=xs) (x:=0)
    have t : 2^(k+1)≤width a := by
      cases a with
      | zero => exact (w (Nat.zero_le _)).elim
      | succ a =>
        rw [width,Nat.pow_le_pow_iff_right (by decide : 1<2)] at w
        exact Nat.pow_le_pow_right (by decide) (by omega)
    have := heavy p
    refine .leaf ⟨by omega,?_⟩
    intro n m
    have u := largest m
    cases n with
    | zero => omega
    | succ n =>
      rw [width] at u
      have := (Nat.pow_le_pow_iff_right (by decide : 1<2)).mp (show 2^n≤2^(k+1) by omega)
      omega

#print axioms arithmetic
end OrderedDepth
end Envelope
