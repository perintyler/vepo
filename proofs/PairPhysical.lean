import PairSearch
namespace Envelope
namespace HistoryPairRead
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript
variable {F f D : Nat → Nat} {C lo hi fuel : Nat} {reply : Nat → Bool} {U : Extension}

def chain (B x y k : Nat) := HistoryPairProbe.test B x y (List.range' (B+1) (k-1))

def Probe (H : Row) (B x y c k : Nat) :=
  Picks (Path (chain B x y k) H) [x,B] c

def Recorded (H : Row) (B x y c C : Nat) (reply : Nat → Bool) :=
  ∀ L, 1≤L → L≤2*C+1 → (reply L=true ↔ Probe H B x y c L)

theorem schedule (h : Bound I H B) (p : I x) (q : I y) (l : 1≤k) :
    Legal I (chain B x y k) ∧ Separate I H (chain B x y k) ∧
    Prune.Narrow (chain B x y k) 2 ∧ Fits k (chain B x y k).fresh ∧ x≠B ∧
    Over (Leaves.Vis I (chain B x y k)) [x,B] := by
  have u := h.visible _ p
  have o : ∀ i∈List.range' (B+1) (k-1), B+1≤i := HistoryOldPadding.late
  have z : B∉List.range' (B+1) (k-1) := fun t => by have := o _ t;omega
  have e : x∉List.range' (B+1) (k-1) := fun t => by have := o _ t;omega
  refine ⟨HistoryPairProbe.legal (List.nodup_range' ..) z e p q,Leaves.sep h ?_,
    HistoryPairProbe.narrow,⟨B::List.range' (B+1) (k-1),by simp;omega,
      fun i t => List.mem_cons.mpr t⟩,by omega,?_⟩
  · rintro i (rfl|s)
    · omega
    have := o _ s;omega
  intro i t
  rcases List.mem_cons.mp t with rfl|m
  · exact .inl p
  exact .inr (.inl (List.mem_singleton.mp m))

theorem physical (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y) (z : c≠x)
    (b : Best H [x,y] c n) (l : 1≤k) : Probe H B x y c k ↔ Before n c (k-1) x := by
  have e : B∉List.range' (B+1) (k-1) := fun t => by
    have := HistoryOldPadding.late _ t;omega
  have a := HistoryPairProbe.price (schedule h p q l).2.1 p q u
    (List.nodup_range' ..) e z b
  simpa only [Probe,chain,List.length_range'] using a

def plan (C x y c fuel : Nat) :=
  search x c fuel (bottom y c) (HistoryPairRead.top C y c)

theorem recover (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y) (z : c≠x)
    (b : Best H [x,y] c n) (l : Ceiling C I H) (r : Recorded H B x y c C reply)
    (a : HistoryPairRead.top C y c<bottom y c+2^fuel) :
    readout reply (plan C x y c fuel)=n ∧
    (trace reply (plan C x y c fuel)).length≤fuel ∧
    ∀ L∈trace reply (plan C x y c fuel), 1≤L ∧ L≤2*C+1 := by
  have t := HistoryPairRead.range u p q z b l
  have e : HistoryPairRead.top C y c≤2*C := by unfold HistoryPairRead.top;split <;> omega
  have v : Answers x c n (HistoryPairRead.top C y c) reply := by
    intro j i
    have m : 1≤HistoryPairRead.length x c j := by unfold HistoryPairRead.length;omega
    have g : HistoryPairRead.length x c j≤2*C+1 := by
      unfold HistoryPairRead.length offset;split <;> omega
    rw [r _ m g,physical h u p q z b m,HistoryPairRead.length,Nat.add_sub_cancel]
    exact cut z
  obtain ⟨d,f,s⟩ := correct t.1 t.2 a v
  exact ⟨d,f,fun L m => ⟨(s L m).1,Nat.le_trans (s L m).2 (by omega)⟩⟩

#print axioms schedule
#print axioms physical
#print axioms recover
end HistoryPairRead
end Envelope
