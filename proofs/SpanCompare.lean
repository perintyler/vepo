import SpanWire
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem compare (h : Bound I H B) (g : Bound I G B) (l : v.sum<B)
    (r : Limited d 2 I H G w) (j : Face w v) (o : Over I (v.map F))
    (p : y∈v) (z : y≠a) (t : a∈v) (b : c<B) (e : size k (width w)≤d) :
    (∃ n, Best H (v.map F) c n ∧ n≤HistoryCaps.total k D v) ↔
    (∃ n, Best G (v.map F) c n ∧ n≤HistoryCaps.total k D v) := by
  rw [← HistoryShape.cost h l (List.Subset.refl _) o p z t b,
      ← HistoryShape.cost g l (List.Subset.refl _) o p z t b]
  have a' : Legal I (wire v v B k a F D) := lawfulWire o
  obtain ⟨_,u⟩ := a'.1
  have q := after r a' (wireSep h) (wireSep g) HistoryJoin.binary (fitsWire j)
    (by unfold size at e;omega)
  exact HistoryHorizon.recover (Nat.le_refl _) (room h u) (room g u) q j
    ⟨y,p,a,t,z⟩ (tip B k) (visibleTip v B k) c

theorem forbid (h : Bound I H B) (g : Bound I G B) (r : Limited d 2 I H G w)
    (e : size k (width w)≤d) (s : Gap k I H G w) (j : Face w v) (m : Mixed v)
    (o : Over I (v.map F)) (q : Best H (v.map F) c n) (u : Best G (v.map F) c t) :
    t≤n := by
  apply Nat.le_of_not_lt
  intro l
  obtain ⟨D,i,b⟩ := s v j m F o c n t q u l
  obtain ⟨y,p,a,t',z⟩ := m
  let T := B+v.sum+1
  have x : B≤T := by unfold T;omega
  have f : v.sum<T := by unfold T;omega
  obtain ⟨_,j'⟩ := Copies.common q.1 _ (List.mem_map_of_mem p)
  have y' := ((raiseBound h x).row _ _ _ j').2
  have z' := HistorySpan.compare (D:=D) (raiseBound h x) (raiseBound g x) f r j o p z t' y' e
  obtain ⟨n',u',l'⟩ := z'.mp ⟨n,q,i⟩
  have := (unique u u').2
  omega

#print axioms compare
#print axioms forbid
end HistorySpan
end Envelope
