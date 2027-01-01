import ConflictChoice
namespace Envelope
namespace Conflicts
namespace Matching
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}
open Classes (delete rest)

theorem schedule (p : Pairs E D xs n) (d : xs.Nodup)
    (u : xs.length+forced D xs ≤ 2*k) (v : 2*xs.length ≤ 3*k+n)
    (w : 0<forced D xs → 2≤k) :
    ∃ l, Plan E D xs l ∧ l≤k := by
  induction p generalizing k with
  | stop => exact finish d E u (by omega) w
  | @step xs i j n x y z a b c t _ ih =>
    by_cases e : 2*xs.length ≤ 3*k
    · exact finish d E u e w
    have f := fixed d x y z a b
    have l := Classes.length d x y z
    obtain ⟨q,r,h⟩ := ih (k:=k-1) ((d.erase _).erase _) (by omega) (by omega) (by omega)
    exact ⟨_,.step x y z a b c t r,by omega⟩

theorem formula (d : xs.Nodup) (h : Pairs E D xs n)
    (u : ∀ q, Pairs E D xs q → q≤n) (k : Nat) :
    (∃ l, Plan E D xs l ∧ l≤k) ↔ price xs.length (forced D xs) n ≤ k := by
  constructor
  · rintro ⟨l,p,b⟩
    obtain ⟨q,r,c⟩ := extract p d
    have := u q r
    unfold price at *
    omega
  intro l
  unfold price at l
  exact schedule h d (by omega) (by omega) (by split at l <;> omega)

def Feasible (m : Nat) (E : Nat → Nat → Prop) (k : Nat) :=
  ∃ xs : Word, xs.Nodup ∧ Classes.Inside m xs ∧ (∀ i, Scalar.privateID m i →
    must m E xs i → i∈xs) ∧
    ∃ n, Pairs E (must m E xs) xs n ∧ (∀ q, Pairs E (must m E xs) xs q → q≤n) ∧
      price xs.length (forced (must m E xs) xs) n ≤ k

theorem optimum (P : I → Nat → Prop) (F : I → Nat → X) (m k : Nat) :
    (∃ qs, Works m (Target.observe m) P F qs ∧ qs.length≤k) ↔
      Feasible m (edge P F) k := by
  rw [Conflicts.optimum]
  constructor
  · rintro ⟨xs,d,s,a,t⟩
    obtain ⟨n,h,u⟩ := maximum (edge P F) (must m (edge P F) xs) d
    exact ⟨xs,d,s,a,n,h,u,(formula d h u k).mp t⟩
  rintro ⟨xs,d,s,a,n,h,u,t⟩
  exact ⟨xs,d,s,a,(formula d h u k).mpr t⟩

theorem exception : price 3 1 1=2 ∧ 1+width 0 1=3 ∧ width 2 1=2 := by decide

#print axioms optimum
#print axioms exception
end Matching
end Conflicts
end Envelope
