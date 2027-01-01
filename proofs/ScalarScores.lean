import ScalarFamily
namespace Envelope
namespace Scalar
open Copies Cells SignedFace Pricing
variable {m a i j k n x : Nat} {w : Word}

def totals (m a : Nat) (w : Word) (n : Nat) :=
  2 ≤ w.length ∧ ∃ j, Best (data m a) w j n

theorem sameTotals (m a : Nat) :
    totals m a = (fun w n => 2 ≤ w.length ∧ Over (domain m) w ∧ n = floor w) := by
  funext w n
  apply propext
  constructor
  · rintro ⟨l,j,e⟩
    exact ⟨l,fun x p => ((sum.mp e.1).1 x p).1,score e⟩
  rintro ⟨l,o,rfl⟩
  obtain ⟨j,s⟩ := commonCost a o
  obtain ⟨d,n,b⟩ := attain s
  exact ⟨l,d,score b ▸ b⟩

theorem tied (l : 2 ≤ w.length) (h : Sum (data m a) w j (floor w)) :
    Sum (data m 0) w j (floor w) := by
  obtain ⟨f,g⟩ := sum.mp h
  have b : j ≠ 0 := by
    obtain ⟨x,e⟩ := List.exists_mem_of_ne_nil w (fun t => by simp [t] at l)
    have z := (f x e).2
    unfold A B privateID at z
    omega
  apply sum.mpr
  refine ⟨f,?_⟩
  unfold amount floor at *
  grind

abbrev Reply := PrivateQuery.Reply
def reply (m a : Nat) (w : Word) : Reply :=
  fun i n => 2 ≤ w.length ∧ Best (data m a) w i n

theorem other (l : 2 ≤ w.length) (p : Best (data m 0) w j n)
    (z : j ≠ i) : Best (data m i) w j n := by
  have e := score p
  subst n
  have c : Sum (data m i) w j (floor w) := by
    obtain ⟨r,q⟩ := sum.mp p.1
    have ne : j ≠ 0 := by
      obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (fun t => by simp [t] at l)
      have u := (r x m).2
      unfold A B privateID at u
      omega
    exact sum.mpr ⟨r,by simpa [amount,z,ne] using q⟩
  refine ⟨c,fun d y t => ?_⟩
  have k : floor w ≤ y := (sum.mp t).2.symm ▸ minimum m i d w
  rcases Nat.eq_or_lt_of_le k with rfl|f
  · exact p.2 _ _ (tied l t)
  exact .inl f

theorem insulated (z : ¬∃ n, reply m 0 w i n) :
    reply m 0 w = reply m i w := by
  funext j n
  apply propext
  constructor
  · rintro ⟨l,p⟩
    exact ⟨l,other l p (fun e => z ⟨_,l,e ▸ p⟩)⟩
  rintro ⟨l,p⟩
  obtain ⟨_,b⟩ := commonCost 0 (m:=m) (w:=w) (fun x y => ((sum.mp p.1).1 x y).1)
  obtain ⟨d,r,t⟩ := attain b
  have g := other l t (fun e => z ⟨_,l,e ▸ t⟩)
  obtain ⟨rfl,rfl⟩ := unique g p
  exact ⟨l,t⟩

#print axioms sameTotals
#print axioms insulated
end Scalar
end Envelope
