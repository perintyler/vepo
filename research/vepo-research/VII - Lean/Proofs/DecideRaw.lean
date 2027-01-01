import DecideGaps
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

open Competition Prefix

theorem agreement (fork : Bool) (h : Valid H I T) (a : Listed I H ids targets)
    (o : Over I u) (r : Over I v) :
    agree fork T ids targets u v = true ↔
      (∀ y, Live H I u y ↔ Live H I v y) ∧
      ∀ i j, Needed fork H I u v i j → EqualAt H u v i j := by
  simp only [agree,Bool.and_eq_true,List.all_eq_true,beq_iff_eq,Bool.or_eq_true,
    Bool.not_eq_true']
  constructor
  · rintro ⟨s,g⟩
    have b (y : Nat) : Live H I u y ↔ Live H I v y := by
      by_cases m : y ∈ targets
      · rw [← canLaw h a o,← canLaw h a r,s y m]
      exact ⟨fun t => False.elim (m (onList a o t)),fun t => False.elim (m (onList a r t))⟩
    refine ⟨b,fun i j e => ?_⟩
    obtain ⟨p,q⟩ := members b e
    have y := g i (onList a o p) j (onList a o q)
    rw [(relevance h a o r).mpr e] at y
    exact (gapLaw h o r b e).mp (y.resolve_right (by decide))
  rintro ⟨b,g⟩
  constructor
  · intro i _
    exact Bool.eq_iff_iff.mpr ((canLaw h a o).trans ((b i).trans (canLaw h a r).symm))
  intro i _ j _
  cases y : relevant fork T ids targets u v i j with
  | false => exact .inr rfl
  | true =>
    have e := (relevance h a o r).mp y
    exact .inl ((gapLaw h o r b e).mpr (g _ _ e))

theorem oldTest (h : Valid H I T) (a : Listed I H ids targets)
    (o : Over I u) (r : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    agree false T ids targets u v = true ↔ OldOnly H I u v := by
  rw [agreement false h a o r,Competition.exactLaw o r l g]
  rfl

theorem forkTest (h : Valid H I T) (a : Listed I H ids targets)
    (o : Over I u) (r : Over I v) :
    agree true T ids targets u v = true ↔ Match H I u v := by
  rw [agreement true h a o r]
  simp only [Needed,ite_true,and_imp,Match,EqualAt]

theorem decideRaw (fork : Bool) (h : Valid H I T) (a : Listed I H ids targets)
    (o : Over I u) (r : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (cutoff : Bound I H B) :
    agree fork T ids targets u v = true ↔
      Raw H I u v (if fork then fun _ => True else NoFork) := by
  cases fork
  · exact (oldTest h a o r l g).trans (unaryLaw cutoff o r l g).symm
  exact (forkTest h a o r).trans (rawLaw (fun _ _ => trivial) cutoff o r l g).symm

#print axioms agreement
#print axioms decideRaw
end Winners
end Envelope
