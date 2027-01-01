import UnknownLaw
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {f g : Nat → Nat}

def Table (C B : Nat) (H : Row) (x y : Nat) (f : Nat → Nat) :=
  ∀ k, 1≤k → k≤2*C+2 → Probe H B x y (f k) k

def one (C x y : Nat) (f : Nat → Nat) : Option (Nat × Nat) :=
  let c := f (2*C+2)
  if c=x then none else
    some (readout (fun k => f k==c) (HistoryPairRead.strategy C x y c),c)

theorem oneLaw (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y)
    (l : Ceiling C I H) (t : Table C B H x y f) :
    HistoryUnknown.one C x y f=some (n,c) ↔ c≠x ∧ Best H [x,y] c n := by
  let z := f (2*C+2)
  have m : 1≤2*C+2 := by omega
  have a : Probe H B x y z (2*C+2) := t _ m (Nat.le_refl _)
  have eq : ∀ i, Probe H B x y i (2*C+2) → z=i := by
    rintro i ⟨_,_,b⟩
    exact (unique a.2.choose_spec b).1
  by_cases r : z=x
  · have no : c≠x → ¬ Best H [x,y] c n := by
      intro d b
      have w := HistoryPairProbe.cap l p q b
      have o : HistoryPairRead.length x c n≤2*C+2 := by
        unfold HistoryPairRead.length HistoryPairRead.offset;split <;> omega
      exact d ((eq c ((off h u p q d m).mpr ⟨n,b,o⟩)).symm.trans r)
    simp only [HistoryUnknown.one,show f (2*C+2)=x from r,ite_true]
    exact iff_of_false (by simp) (fun v => no v.1 v.2)
  obtain ⟨i,b⟩ := extract h u p q r m a
  have w : Recorded H B x y z C (fun k => f k==z) := by
    intro k j s
    simp only [beq_iff_eq]
    have o := t k j (by omega)
    exact ⟨fun e => e ▸ o,fun v => (unique o.2.choose_spec v.2.choose_spec).1⟩
  have e := (HistoryPairRead.achieves C _ _ _ _ _ _ _ _ h u l p q r b w).1
  have result : HistoryUnknown.one C x y f=some (i,z) := by
    change (if z=x then none else some (readout (fun k => f k==z)
      (HistoryPairRead.strategy C x y z),z))=_
    rw [ite_eq_right r,e]
  rw [result,Option.some.injEq,Prod.mk.injEq]
  constructor
  · rintro ⟨rfl,rfl⟩
    exact ⟨r,b⟩
  intro g
  exact ⟨(unique b g.2).2,(unique b g.2).1⟩

#print axioms oneLaw
end HistoryUnknown
end Envelope
