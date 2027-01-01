import PaddingTrim
namespace Envelope
namespace HistoryPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem realize (h : Bound I H B) (g : Bound I G B) (r : UnitRows I H) (s : UnitRows I G)
    (t : Limited d 1 I H G u) (e : u.eraseDups=A++C) (l : A.length≤d) (j : A=v++D)
    (n : Named C f) (p : C.map f ⊆ v.map F) (m : Mixed v) (o : Over I (v.map F)) :
    EqualPicks H G (v.map F) := by
  have b := picked m
  have q : v⊆A := fun _ x => j.symm ▸ List.mem_append_left D x
  have a := Arms.distinct u
  rw [e] at a
  have nd := (List.nodup_append.mp a).1
  have z := HistoryPadding.named h e n (fun i x => o i (p x))
  let E := HistoryLine.line A v B (owner v) F
  have legal : Legal I E :=
    HistoryLine.legal q (fun _ b => h.visible _ (o _ b)) (List.Subset.refl _) o b
  have fit : Fits d E.fresh :=
    ⟨A.map (tip B 0),by simpa using l,by rintro _ ⟨i,x,rfl⟩;exact List.mem_map_of_mem x⟩
  have y := t E legal (HistoryLine.sep h) (HistoryLine.sep g) (fun _ _ => Nat.le_refl _) fit _
    z (HistoryPadding.visible e (fun i x => o i (p x)))
  intro i
  have a := y.2.2 i
  unfold E at a
  rw [HistoryPadding.trim h r nd j o b e z p,HistoryPadding.trim g s nd j o b e z p] at a
  exact (HistoryLine.winner h q o m).symm.trans (a.trans (HistoryLine.winner g q o m))

theorem filtered (d : Nat) : Filtered d := by
  rintro I H G B u w h g r s o m t l ⟨y,a,b,z⟩
  obtain ⟨A,C,e,j,f,n,p⟩ := HistoryPadding.split l
  have q := Arms.distinct u
  rw [e] at q
  have nd := (List.nodup_append.mp q).1
  let v := A.take y.length
  have len : v.length=y.length := by simp [v,j,Nat.min_eq_left b]
  obtain ⟨F,k⟩ := place ((List.take_sublist ..).nodup nd) len
  have c := HistoryCover.support (u:=w) (v:=y) (fun i => (z i).symm) a
  have m' := mixedRatio m z a
  apply move z a m
  rw [← k]
  apply realize h g r s t e (by omega) (List.take_append_drop ..).symm n
  · rw [k]
    exact p.trans c
  · exact imageMixed (by rw [k];exact m')
  rw [k]
  exact fun _ x => o _ (HistoryCover.support z (positive m) x)

theorem law : Transfer d k 1 1 Q P ↔ Condition d k Q P :=
  ⟨HistoryMutual.necessary,fun t => HistoryAliases.sufficient t (filtered d)⟩

#print axioms realize
#print axioms filtered
#print axioms law
end HistoryPadding
end Envelope
