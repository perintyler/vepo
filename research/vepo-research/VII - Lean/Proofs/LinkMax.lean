import LinkOff
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

variable {on : Bool} {f F : Nat → Nat}

def Direct (u w : Word) := Mixed u ∧ ∃ f, Named u f ∧ Ratio (u.map f) w

theorem maximaEq (o : Over I v) (t : Off I H G) : maxima H v=maxima G v := by
  apply List.filter_congr
  intro i p
  have a := o _ (List.mem_eraseDups.mp p)
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  exact ⟨fun h j q e r => h j q e ((t j i (o j q) a e).mpr r),
    fun h j q e r => h j q e ((t j i (o j q) a e).mp r)⟩

theorem fewer (p : Mark w a b) :
    ¬w⊆maxima (link w a b on) v := by
  classical
  intro q
  obtain ⟨t,_⟩ := List.mem_filter.mp (q p.1)
  obtain ⟨_,h⟩ := List.mem_filter.mp (q p.2.1)
  exact of_decide_eq_true h a (List.mem_eraseDups.mp t) p.2.2
    ⟨_,.inr ⟨rfl,rfl,rfl⟩⟩

theorem stable (p : Mark w a b) (s : v⊆w) (z : ¬Ratio v w) :
    Same (link w a b true) (link w a b false) v := by
  have e := maximaEq (I:=members w) (v:=v) (fun _ r => s r) (reach (a:=a) (b:=b))
  refine ⟨e,fun _ => and_congr Iff.rfl (exists_congr (off p s z _)),?_⟩
  rw [e]
  let u := maxima (link w a b false) v
  intro c
  apply and_congr_right
  intro l
  have x : u⊆w := fun _ r => s (List.mem_eraseDups.mp (List.mem_filter.mp r).1)
  have d : 0<u.length := Nat.lt_of_lt_of_le (by decide) l
  have q : ¬Ratio u w := fun r => fewer p (v:=v) (on:=false)
    (HistoryCover.support (fun i => (r i).symm) d)
  exact exists_congr (off p x q c)

theorem unseen (p : Mark w a b) (d : ¬Direct u w) :
    AtMost 0 (members w) (link w a b true) (link w a b false) u := by
  by_cases m : Mixed u
  · apply HistoryZero.sufficient reach _ m
    intro f n o
    exact stable p (fun _ q => o _ q) (fun r => d ⟨m,f,n,r⟩)
  exact (HistoryZero.alone (bound p true) (bound p false) m).mpr
    (units (unit ..) (unit ..))

#print axioms maximaEq
#print axioms fewer
#print axioms stable
#print axioms unseen
end HistoryDirect
end Envelope
