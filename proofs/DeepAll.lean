import DeepColumn
namespace Envelope
namespace HistoryDeep
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong
variable {on detour : Bool}

theorem stable (q : Legal I E) (s : Separate I H E) (t : Fits d E.fresh)
    (f : ¬E.fresh a) (h : Far H a d) (j : Move H G a) :
    StableBelow (Path E H) (Path E G) w (w.length*d) a := by
  refine ⟨?_,?_,fun _ _ p e => HistoryDeep.small q s p (h.low _ e) t⟩
  · intro c n p
    obtain ⟨m,y,_⟩ := cost j p
    exact ⟨m,y⟩
  intro c n p l
  by_cases e : c=a
  · subst c
    have b := high s f h p
    rw [Nat.mul_succ] at b
    have z : w=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    exact p
  obtain ⟨m,y,b⟩ := cost j p
  rwa [← b e]

theorem all (q : Legal I E) (s : Separate I H E) (r : Separate I G E)
    (t : Fits d E.fresh) (f : ¬E.fresh a) (h : Far H a d) (g : Far G a d)
    (j : Move H G a) (k : Move G H a) (w : Word) : Same (Path E H) (Path E G) w := by
  have p : ∀ u i, Picks (Path E H) u i ↔ Picks (Path E G) u i := by
    intro u i
    have x := HistoryDeep.stable (w:=u) q s t f h j
    have y := HistoryDeep.stable (w:=u) q r t f g k
    exact ⟨HistoryLong.pass x y,HistoryLong.pass y x⟩
  have o : Off (fun _ => True) (Path E H) (Path E G) := by
    intro x y _ _ _
    constructor <;> rintro ⟨_,b⟩
    · obtain ⟨_,l,_⟩ := walk j b
      exact ⟨_,l⟩
    obtain ⟨_,l,_⟩ := walk k b
    exact ⟨_,l⟩
  have e := maximaEq (v:=w) (fun _ _ => trivial) o
  exact ⟨e,p w,by rw [e];exact p _⟩

#print axioms stable
#print axioms all
end HistoryDeep
end Envelope
