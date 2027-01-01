import PaddingSurvive
namespace Envelope
namespace HistoryPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem retain {p : Nat → Bool} (e : A=v++D) (n : A.Nodup)
    (h : ∀ i∈A, p i=true ↔ i∈v) : A.filter p=v := by
  subst A
  have d := (List.nodup_append.mp n).2.2
  rw [List.filter_append,List.filter_eq_self.mpr (fun i b =>
    (h i (List.mem_append_left _ b)).mpr b),List.filter_eq_nil_iff.mpr (fun i b t =>
    d i ((h i (List.mem_append_right _ b)).mp t) i b rfl),List.append_nil]

theorem trim (h : Bound I H B) (r : UnitRows I H) (n : A.Nodup)
    (j : A=v++D) (o : Over I (v.map F)) (b : a∈v)
    (e : u.eraseDups=A++C) (z : Named u (label A B f)) (p : C.map f ⊆ v.map F) :
    maxima (Path (HistoryLine.line A v B a F) H) (u.map (label A B f))=v.map (tip B 0) := by
  classical
  have s : v⊆A := fun _ t => j.symm ▸ List.mem_append_left D t
  let J := Path (HistoryLine.line A v B a F) H
  let test : Nat → Bool := fun x => decide (∀ y∈u.map (label A B f), y≠x → ¬Reach J y x)
  have c : (C.map f).filter test=[] := by
    apply List.filter_eq_nil_iff.mpr
    intro x t g
    simp only [test,decide_eq_true_eq] at g
    exact dead (a:=a) h r s o e z p t g
  have y : A.filter (test ∘ tip B 0)=v := by
    apply retain j n
    intro i t
    simp only [Function.comp_apply,test,decide_eq_true_eq]
    exact fresh h s o b e z p t
  change (u.map (label A B f)).eraseDups.filter test=_
  rw [HistoryShape.ordered z,applyNames e,List.filter_append,c,List.append_nil,
    List.filter_map,y]

#print axioms retain
#print axioms trim
end HistoryPadding
end Envelope
