import SharpWidth
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

def split (n : Nat) : Word := 0::0::List.replicate (n-2) 1

theorem mass (l : 5≤n) :
    (split n).length=n ∧ (split n).count 0=2 ∧ (split n).count 1=n-2 := by
  have z : 0∉List.replicate (n-2) (1:Nat) := by simp [List.mem_replicate]
  simp [split,List.count_eq_zero_of_not_mem z]
  omega

theorem sites (l : 5≤n) (i : Nat) : i∈split n ↔ i=0 ∨ i=1 := by
  simp [split,List.mem_replicate,show n-2≠0 by omega]

theorem odd (a : 2≤k) (l : 5≤width u) (c : width u%2=1)
    (b : ¬width u ∣ u.length) :
    Transfer d k 1 1 (listed [u]) (listed [u]) ↔ width u≤d := by
  obtain ⟨r,s,t⟩ := mass l
  apply threshold (w:=split (width u)) _ _ _ _ r (r.symm ▸ b)
  · exact ⟨0,(sites l _).mpr (.inl rfl),1,(sites l _).mpr (.inr rfl),by decide⟩
  · refine ⟨0,?_⟩
    rw [s,r,Nat.Coprime,Nat.gcd_comm,Nat.gcd_rec,c]
    decide
  · intro i p
    rcases (sites l i).mp p with rfl|rfl <;> omega
  exact ⟨[0,1],a,fun i h => by simpa using (sites l i).mp h⟩

theorem five :
    Transfer d 2 1 1 (listed [[0,0,1,2,3,4]]) (listed [[0,0,1,2,3,4]]) ↔ 5≤d :=
  odd (by decide) (by decide) (by decide) (by decide)

#print axioms mass
#print axioms sites
#print axioms odd
#print axioms five
end HistorySharp
end Envelope
