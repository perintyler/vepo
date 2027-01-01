import PairedRun
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

def Distinguishes (s : Test) (w : Word) :=
  ∀ i∈w, ∀ j∈w, readout (both (bit i) (bit j)) s=decide (i=j)

def Diagonal (s : Test) (w : Word) (k : Nat) :=
  ∀ i∈w, (trace (both (bit i) (bit i)) s).length≤k

theorem counts (p : Nat → Bool) (w : Word) :
    (w.filter p).length+(w.filter fun i => !p i).length=w.length := by
  induction w with
  | nil => simp
  | cons i w ih =>
    cases a : p i <;> simp [a] <;> omega

theorem capacity {s : Test} (a : w.Nodup) (p : Distinguishes s w) (d : Diagonal s w k) :
    w.length≤2^k := by
  induction s generalizing w k with
  | stop y =>
    have r : w.length≤1 := by
      match w with
      | [] | [_] => simp
      | i::j::v =>
        have b := p i (by simp) i (by simp)
        have t := p i (by simp) j (by simp)
        have z := (b.symm.trans t)
        simp at z
        exact ((List.nodup_cons.mp a).1 (by simp [z])).elim
    exact Nat.le_trans r (Nat.two_pow_pos _)
  | ask L step ih =>
    cases k with
    | zero =>
      cases w with
      | nil => simp
      | cons i v =>
        have := d i (by simp)
        simp [trace] at this
    | succ k =>
      let y := fun i => bit i L
      have r : ∀ (f : Nat → Bool) (b : Bool), (∀ i, f i=true → bit i L=b) →
          (w.filter f).length≤2^k := by
        intro f b h
        apply ih (b,b) (a.filter _)
        · intro i u j v
          obtain ⟨i',z⟩ := List.mem_filter.mp u
          obtain ⟨j',e⟩ := List.mem_filter.mp v
          have x := p i i' j j'
          simpa only [readout,both,h _ z,h _ e] using x
        intro i m
        obtain ⟨i',z⟩ := List.mem_filter.mp m
        have t := d i i'
        simpa only [trace,both,h _ z,List.length_cons,Nat.succ_le_succ_iff] using t
      have b := r y true (fun _ i => i)
      have c := r (fun i => !y i) false (fun i z => by simpa [y] using z)
      rw [Nat.pow_succ]
      have := counts y w
      omega

#print axioms counts
#print axioms capacity
end HistoryPaired
end Envelope
