import PairBounds
namespace Envelope
namespace HistoryPairRead
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript
variable {F f D : Nat → Nat} {C lo hi fuel : Nat} {reply : Nat → Bool} {U : Extension}

def search (x c : Nat) : Nat → Nat → Nat → Tree Nat Bool Nat
  | 0,lo,_ => .stop lo
  | k+1,lo,hi =>
    if lo<hi then
      let j := (lo+hi)/2
      .ask (HistoryPairRead.length x c j) fun b =>
        if b then search x c k lo j else search x c k (j+1) hi
    else .stop lo

def Answers (x c n hi : Nat) (reply : Nat → Bool) :=
  ∀ j, j<hi → (reply (HistoryPairRead.length x c j)=true ↔ n≤j)

theorem correct (a : lo≤n) (b : n≤hi) (s : hi<lo+2^fuel)
    (r : Answers x c n hi reply) :
    readout reply (search x c fuel lo hi)=n ∧
    (trace reply (search x c fuel lo hi)).length≤fuel ∧
    ∀ L∈trace reply (search x c fuel lo hi), 1≤L ∧ L≤hi+1 := by
  induction fuel generalizing lo hi with
  | zero =>
    rw [Nat.pow_zero] at s
    simp [search,readout,trace];omega
  | succ k ih =>
    rw [Nat.pow_succ] at s
    by_cases p : lo<hi
    · let j := (lo+hi)/2
      have z : j<hi := by unfold j;omega
      have f : lo≤j := by unfold j;omega
      have e : 1≤HistoryPairRead.length x c j ∧ HistoryPairRead.length x c j≤hi+1 := by
        unfold HistoryPairRead.length offset
        split <;> omega
      rw [search,ite_eq_left p,readout,trace]
      change readout reply (if reply (HistoryPairRead.length x c j) then _ else _)=_ ∧ _
      by_cases h : reply (HistoryPairRead.length x c j)=true
      · have l := (r j z).mp h
        obtain ⟨u,v,w⟩ := ih a l (by unfold j;omega)
          (fun i t => r i (by omega))
        simp only [show (lo+hi)/2=j from rfl,h,ite_true,List.length_cons,List.mem_cons]
        exact ⟨u,by omega,fun L t => t.elim (fun p => p.symm ▸ e)
          (fun q => ⟨(w L q).1,Nat.le_trans (w L q).2 (by omega)⟩)⟩
      have l : j+1≤n := Nat.lt_of_not_ge (fun q => h ((r j z).mpr q))
      obtain ⟨u,v,w⟩ := ih l b (by unfold j;omega) r
      simp only [show (lo+hi)/2=j from rfl,ite_eq_right h,List.length_cons,List.mem_cons]
      exact ⟨u,by omega,fun L t => t.elim (fun p => p.symm ▸ e) (w L)⟩
    simp [search,p,readout,trace];omega

#print axioms correct
end HistoryPairRead
end Envelope
