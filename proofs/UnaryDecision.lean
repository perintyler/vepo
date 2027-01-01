import PaddingLaw
namespace Envelope
namespace HistoryUnarySolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem pushSupply (p : HistoryMutual.Supplies d u v) (f : Nat → Nat)
    (l : width v≤width (v.map f)) : HistoryMutual.Supplies d u (v.map f) := by
  refine ⟨Nat.le_trans p.1 (Nat.add_le_add_left l _),?_⟩
  rcases p.2 with ⟨a,F,r⟩|⟨x,a,b,r⟩
  · exact .inl ⟨a,f ∘ F,by simpa only [List.map_map] using HistoryCover.push r f⟩
  exact .inr ⟨x.map f,by simpa using a,by simpa using b,HistoryCover.push r f⟩

theorem decodeSupply (p : HistoryMutual.Supplies d u (code w)) :
    HistoryMutual.Supplies d u w := by
  have l : width (code w)≤width w := by
    apply overCap (HistoryInterface.capLaw.mpr (show width (List.range (width w))≤width w by
      simp [rangeWidth]))
    intro i t
    obtain ⟨j,h,rfl⟩ := List.mem_map.mp t
    exact List.mem_range.mpr (List.idxOf_lt_length_iff.mpr (List.mem_eraseDups.mpr h))
  have a := pushSupply p (decode w.eraseDups) (by rwa [backCode])
  rwa [backCode] at a

def check (d k : Nat) (T S : List Word) :=
  (HistorySolver.project k S).all fun v => T.any fun u => candidate d u v

theorem law : check d k T S=true ↔ Transfer d k 1 1 (listed T) (listed S) := by
  rw [HistoryPadding.law,check,List.all_eq_true]
  constructor
  · intro q w p
    have b := (codeInList p).1
    obtain ⟨u,a,t⟩ := List.any_eq_true.mp (q _ b)
    exact ⟨u,a,decodeSupply ((candidateLaw (HistorySolver.member b).1).mp t)⟩
  intro q w b
  obtain ⟨u,a,t⟩ := q _ (HistorySolver.member b)
  exact List.any_eq_true.mpr ⟨u,a,(candidateLaw (HistorySolver.member b).1).mpr t⟩

#print axioms pushSupply
#print axioms decodeSupply
#print axioms law
end HistoryUnarySolve
end Envelope
