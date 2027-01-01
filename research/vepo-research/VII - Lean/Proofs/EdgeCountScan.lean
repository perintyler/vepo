import EdgeCountLower
namespace Envelope
namespace HistoryEdgeCount
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def ask (p : Pair) : Ask := (p,HistoryPairRead.length p.1 p.2 1)

def scan : List Pair → Tester
  | [] => .stop true
  | p::ps => .ask (HistoryEdgeCount.ask p,HistoryEdgeCount.ask p) fun a =>
    if (a.1=p.2 ↔ a.2=p.2) then scan ps else .stop false

theorem scanLaw (f g : Reader) (ps : List Pair) :
    (readout (joint f g) (scan ps)=true ↔
      ∀ p∈ps, (f (HistoryEdgeCount.ask p)=p.2 ↔ g (HistoryEdgeCount.ask p)=p.2)) ∧
    (trace (joint f g) (scan ps)).length≤ps.length ∧
    ∀ q∈trace (joint f g) (scan ps), ∃ p∈ps, q=(HistoryEdgeCount.ask p,HistoryEdgeCount.ask p) := by
  induction ps with
  | nil => simp [scan,readout,trace]
  | cons p ps ih =>
    rw [scan,readout,trace]
    split
    · next e =>
      simp only [joint] at e
      refine ⟨?_,Nat.succ_le_succ ih.2.1,?_⟩
      · simpa only [List.forall_mem_cons,e,true_and] using ih.1
      intro q t
      rcases List.mem_cons.mp t with rfl|u
      · exact ⟨p,by simp,rfl⟩
      obtain ⟨a,h,l⟩ := ih.2.2 q u
      exact ⟨a,List.mem_cons_of_mem p h,l⟩
    next e =>
      simp only [joint] at e
      refine ⟨?_,by simp [trace],?_⟩
      · simp [readout,e]
      intro q t
      simp only [trace,List.mem_singleton] at t
      exact ⟨p,by simp,t⟩

theorem observed {f : Reader} (a : HistoryEdgeCount.Has I B H f) (p : I x) (q : I y) :
    f (HistoryEdgeCount.ask (x,y))=y ↔ Probe H B x y y (HistoryPairRead.length x y 1) := by
  have b := a (HistoryEdgeCount.ask (x,y)) ⟨p,q,by simp [HistoryEdgeCount.ask,HistoryPairRead.length]⟩
  constructor
  · intro e;rw [e] at b;exact b
  exact fun v => (unique b.2.choose_spec v.2.choose_spec).1

#print axioms scanLaw
#print axioms observed
end HistoryEdgeCount
end Envelope
