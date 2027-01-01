import DecideFull
import ExactReach
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

/-- Lower old rank first. At the same old rank the right candidate comes first. -/
def joint (H G : Row) (x c n : Nat) :=
  (∃ i, c=2*i+1 ∧ H x i n) ∨ (∃ j, c=2*j ∧ G x j n)

theorem oddRow : joint H G x (2*i+1) n ↔ H x i n := by
  constructor
  · rintro (⟨k,e,t⟩|⟨k,e,_⟩)
    · exact (show k=i by omega) ▸ t
    omega
  exact fun p => .inl ⟨i,rfl,p⟩

theorem evenRow : joint H G x (2*i) n ↔ G x i n := by
  constructor
  · rintro (⟨k,e,_⟩|⟨k,e,t⟩)
    · omega
    exact (show k=i by omega) ▸ t
  exact fun p => .inr ⟨i,rfl,p⟩

theorem sides (c : Nat) : (∃ i, c=2*i+1) ∨ ∃ i, c=2*i := by
  by_cases h : c%2=0
  · exact .inr ⟨c/2,by omega⟩
  exact .inl ⟨c/2,by omega⟩

theorem oddSum : Sum (joint H G) w (2*i+1) n ↔ Sum H w i n := by
  induction w generalizing n with
  | nil => rfl
  | cons _ _ ih => simp only [Sum,oddRow,ih]

theorem evenSum : Sum (joint H G) w (2*j) n ↔ Sum G w j n := by
  induction w generalizing n with
  | nil => rfl
  | cons _ _ ih => simp only [Sum,evenRow,ih]

theorem strict :
    Best (joint H G) w (2*i+1) n ↔ Best H w i n ∧
      ∀ j m, Sum G w j m → ¬ Before m j n i := by
  constructor
  · rintro ⟨s,b⟩
    refine ⟨⟨oddSum.mp s,fun j m t => ?_⟩,fun j m t => ?_⟩
    · have := b _ _ (oddSum.mpr t)
      unfold Before at *;omega
    have := b _ _ (evenSum.mpr t)
    unfold Before at *;omega
  rintro ⟨⟨s,b⟩,g⟩
  refine ⟨oddSum.mpr s,fun c m t => ?_⟩
  rcases sides c with ⟨j,rfl⟩|⟨j,rfl⟩
  · have := b j m (oddSum.mp t)
    unfold Before at *;omega
  have := g j m (evenSum.mp t)
  unfold Before at *;omega

#print axioms strict
end Duel
end Envelope
