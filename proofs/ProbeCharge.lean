import ProbePad
namespace Envelope
namespace HistoryProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact
variable {on detour : Bool}

def enter (a i : Nat) := if i=a then 0 else 1
def fee (a i : Nat) := if i=a then 3 else 0

theorem landing (a : Nat) (w : Word) : Over Visible (w.map (enter a)) := by
  intro i p
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp p
  unfold enter
  split <;> simp [Visible]

theorem bill (a : Nat) (w : Word) :
    Sum (path true true) (w.map (enter a)) 1 (total 3 (fee a) w) := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    refine ⟨min 3 (fee a x),_,?_,ih,rfl⟩
    by_cases e : x=a
    · simpa [enter,fee,e] using HistoryDeletion.short true
    simp [enter,fee,e]
    exact ⟨by simp [Visible],.self _⟩

theorem lower (s : Sum (path true false) (w.map (enter a)) 1 n) :
    total 3 (fee a) w≤n ∧ (a∈w → total 3 (fee a) w<n) := by
  induction w generalizing n with
  | nil => simp [total,Sum] at *
  | cons x w ih =>
    obtain ⟨d,j,p,q,rfl⟩ := s
    obtain ⟨u,v⟩ := ih q
    have eq : total 3 (fee a) (x::w)=min 3 (fee a x)+total 3 (fee a) w := rfl
    rw [eq,List.mem_cons]
    by_cases e : x=a
    · have r : Route (HistoryDeletion.chain true false) 0 1 d := by
        simpa [enter,e] using p.2
      have := HistoryDeletion.length r
      simp [fee,e] at *
      omega
    have z : min 3 (fee a x)=0 := by simp [fee,e]
    rw [z,Nat.zero_add,or_iff_right (Ne.symm e)]
    exact ⟨Nat.le_trans u (Nat.le_add_left _ _),fun t => Nat.lt_of_lt_of_le (v t) (Nat.le_add_left _ _)⟩

theorem separate (p : b∈w) (e : b≠a) :
    ∃ n, Best (path true true) (w.map (enter a)) 1 n ∧ n≤total 3 (fee a) w := by
  obtain ⟨i,n,t⟩ := attain (bill a w)
  have l : 1∈w.map (enter a) := List.mem_map.mpr ⟨b,p,by simp [enter,e]⟩
  obtain ⟨_,_,s⟩ := Copies.common t.1 _ l
  obtain rfl := (stop s).1
  have := t.2 _ _ (bill a w)
  exact ⟨n,t,by unfold Before at this;omega⟩

#print axioms landing
#print axioms bill
#print axioms lower
#print axioms separate
end HistoryProbe
end Envelope
