import SharpEven
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem full (a : 2≤k) (l : 5≤width u) (z : width u≠6)
    (b : ¬width u ∣ u.length) :
    Transfer d k 1 1 (listed [u]) (listed [u]) ↔ width u≤d := by
  by_cases h : width u%2=1
  · exact odd a l h b
  obtain ⟨j,o,c⟩ := parts (n:=width u) (by omega) (by omega)
  obtain ⟨r,s,t,p⟩ := counts j o
  apply threshold (w:=blocks (width u) (part (width u))) _ _ _ _ r (r.symm ▸ b)
  · exact ⟨0,(p _).mpr (.inl rfl),1,(p _).mpr (.inr rfl),by decide⟩
  · exact ⟨0,by rwa [r,s]⟩
  · intro i e
    rcases (p i).mp e with rfl|rfl <;> omega
  exact ⟨[0,1],a,fun i h => by simpa using (p i).mp h⟩

def exampleWord (n : Nat) : Word := 0 :: List.range n

theorem exampleWidth (l : 0<n) : width (exampleWord n)=n := by
  apply Nat.le_antisymm
  · apply overCap (I:=members (List.range n)) (HistoryInterface.capLaw.mpr (Nat.le_of_eq (rangeWidth n)))
    intro i q
    rcases List.mem_cons.mp q with rfl|p
    · exact List.mem_range.mpr l
    exact p
  apply Nat.le_trans (Nat.le_of_eq (rangeWidth n).symm)
  exact overCap (I:=members (exampleWord n)) (HistoryInterface.capLaw.mpr (Nat.le_refl _))
    fun _ p => List.mem_cons_of_mem _ p

theorem family (a : 2≤k) (l : 5≤n) (z : n≠6) :
    Transfer d k 1 1 (listed [exampleWord n]) (listed [exampleWord n]) ↔ n≤d := by
  have h := exampleWidth (n:=n) (by omega)
  have j : ¬width (exampleWord n) ∣ (exampleWord n).length := by
    rw [h,exampleWord,List.length_cons,List.length_range,Nat.dvd_add_right (Nat.dvd_refl _)]
    exact Nat.not_dvd_of_pos_of_lt (by decide) (by omega)
  rw [full a (by omega) (by omega) j,h]

#print axioms full
#print axioms exampleWidth
#print axioms family
end HistorySharp
end Envelope
