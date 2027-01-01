import LongPick
namespace Envelope
namespace HistoryLong
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem agree (q : Legal Visible E) (s : Separate Visible (chain k) E)
    (r : Separate Visible (chain j) E)
    (t : Fits d E.fresh) (l : w.length*d<k) (b : w.length*d<j) :
    ∀ i, Picks (Path E (chain k)) w i ↔ Picks (Path E (chain j)) w i := by
  have a := stable (j:=j) q s t l
  have u := stable (j:=k) q r t b
  exact fun _ => ⟨HistoryLong.pass a u,HistoryLong.pass u a⟩

theorem allReach (E : Extension) (k j x y : Nat) :
    Reach (Path E (chain k)) x y ↔ Reach (Path E (chain j)) x y := by
  constructor <;> rintro ⟨_,p⟩
  · obtain ⟨_,h,_⟩ := move j p
    exact ⟨_,h⟩
  obtain ⟨_,h,_⟩ := move k p
  exact ⟨_,h⟩

theorem indistinct (q : Legal Visible E) (s : Separate Visible (chain k) E)
    (r : Separate Visible (chain j) E)
    (t : Fits d E.fresh) (l : w.length*d<k) (b : w.length*d<j) :
    Same (Path E (chain k)) (Path E (chain j)) w := by
  have a := maximaEq (I:=fun _ => True) (v:=w) (fun _ _ => trivial)
    (fun x y _ _ _ => allReach E k j x y)
  refine ⟨a,agree q s r t l b,?_⟩
  rw [a]
  have f : (maxima (Path E (chain j)) w).length≤w.length :=
    Nat.le_trans List.filter_sublist.length_le (widthLe w)
  have h := Nat.mul_le_mul_right d f
  exact agree q s r t (Nat.lt_of_le_of_lt h l) (Nat.lt_of_le_of_lt h b)

theorem hidden (l : w.length*d<k) (b : w.length*d<j) :
    Limited d m Visible (chain k) (chain j) w := by
  intro E q s r _ t f _ _
  exact indistinct q s r t (by simpa using l) (by simpa using b)

#print axioms agree
#print axioms allReach
#print axioms indistinct
#print axioms hidden
end HistoryLong
end Envelope
