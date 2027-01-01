import RegimePair
namespace Envelope
namespace HistoryBudget
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect

def passes (k : Nat) (r : Option Nat) := r.all fun x => decide (k<x)
def first (T S : List Word) := ((holes T S).minOn? width).map width

theorem firstLaw : passes k (first T S)=true ↔
    ∀ w, w∈S → Mixed w → width w≤k → Supplied (listed T) w := by
  unfold first passes
  cases e : (holes T S).minOn? width with
  | none =>
    exact iff_of_true rfl fun w h p _ => Classical.byContradiction fun z =>
      noMin.mp e w (holesLaw.mpr ⟨h,p,z⟩)
  | some v =>
    simp only [Option.map_some,Option.all_some,decide_eq_true_eq]
    obtain ⟨p,q,z⟩ := holesLaw.mp (List.minOn?_mem e)
    refine ⟨fun a w b c d => Classical.byContradiction fun r => ?_,
      fun h => Nat.lt_of_not_ge fun l => z (h _ p q l)⟩
    exact Nat.not_le_of_lt a (Nat.le_trans (minBound e (holesLaw.mpr ⟨b,c,r⟩)) d)

def small (S : List Word) : Option Nat := if HistoryOld.active S then some 2 else none

theorem smallLaw : passes k (small S)=true ↔ HistoryDirect.Small k (listed S) := by
  unfold small passes HistoryDirect.Small
  split
  · next e =>
      obtain ⟨w,p,m⟩ := HistoryOld.activeLaw.mp e
      simp only [Option.all_some,decide_eq_true_eq]
      exact ⟨Or.inl,fun t => t.resolve_right fun u => u _ p m⟩
  next e =>
    exact iff_of_true rfl (.inr fun w p m => e (HistoryOld.activeLaw.mpr ⟨w,p,m⟩))

def raw (T S : List Word) := if HistoryOld.active T then first T S else small S

theorem rawLaw : passes k (raw T S)=true ↔ HistoryDirect.Check k (listed T) (listed S) := by
  unfold raw HistoryDirect.Check
  split
  · next e =>
      rw [firstLaw]
      exact (and_iff_right (show HistoryZero.Needed k (listed T) (listed S) from
        fun _ _ => HistoryOld.activeLaw.mp e)).symm
  next e =>
    rw [smallLaw]
    constructor
    · rintro (l|l)
      · exact ⟨fun h => (Nat.not_le_of_lt l h).elim,fun _ _ m h =>
          (Nat.not_le_of_lt (HistoryOld.small m l) h).elim⟩
      exact ⟨fun _ ⟨_,p,m⟩ => (l _ p m).elim,fun _ p m => (l _ p m).elim⟩
    intro a
    by_cases l : k<2
    · exact .inl l
    exact .inr fun w p m =>
      e (HistoryOld.activeLaw.mpr (a.1 (Nat.le_of_not_lt l) ⟨w,p,m⟩))

#print axioms firstLaw
#print axioms smallLaw
#print axioms rawLaw
end HistoryBudget
end Envelope
