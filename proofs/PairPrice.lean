import PairChain
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem route (s : Separate I H (test B x y w)) (p : I x) (q : I y)
    (a : w.Nodup) (b : B∉w) (o : H x c i)
    (v : Path (test B x y w) H B c j) :
    (∃ k, H y c k ∧ j=k+1) ∨ (∃ k, H x c k ∧ j=k+w.length+1) := by
  have f := (s.2 _ _ _ o).2
  cases v with
  | old r => exact (s.1 _ (s.2 _ _ _ r).1 (.inl rfl)).elim
  | self r => exact (f r).elim
  | step _ e t =>
    rename_i z j f'
    have ee : z ∈ [y,w.headD x] := by simpa [test] using e
    clear e
    have e := List.mem_cons.mp ee
    rw [List.mem_singleton] at e
    rcases e with rfl|rfl
    · exact .inl ⟨_,(fromOld s q).mp t,rfl⟩
    obtain ⟨k,r,h⟩ := (HistoryLine.toOld s p (HistoryPairProbe.linked a b)
      (fun u => f (.inr u))).mp t
    exact .inr ⟨k,r,by omega⟩

theorem raw (s : Separate I H (test B x y w)) (p : I x)
    (t : Sum H [x,y] c n) : Sum (Path (test B x y w) H) [x,B] c (n+1) := by
  obtain ⟨i,j,a,b,rfl⟩ := HistoryPairCost.split t
  rw [Nat.add_assoc]
  exact pairSum (i:=i) (j:=j+1) ((fromOld s p).mpr a) (Path.step (y:=y) (.inl rfl) (by simp [test]) (.old b))

theorem rival (s : Separate I H (test B x y w)) (p : I x) (r : UnitRows I H)
    (a : w.Nodup) (b : B∉w) :
    Sum (Path (test B x y w) H) [x,B] x (w.length+1) := by
  have z := r.refl _ p
  have e := (HistoryLine.toOld s p (HistoryPairProbe.linked a b)
    (fun u => s.1 x p (.inr u)) (n:=w.length) (c:=x)).mpr ⟨0,z,by simp⟩
  simpa only [Nat.zero_add] using pairSum ((fromOld s p).mpr z)
    (Path.step (x:=B) (.inl rfl) (by simp [test]) e)

#print axioms route
#print axioms raw
#print axioms rival
end HistoryPairProbe
end Envelope
