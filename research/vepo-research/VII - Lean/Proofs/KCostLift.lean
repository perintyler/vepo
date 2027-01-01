import KCostSplit
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

def Pool (k d : Nat) (v : Word) := Mixed v ∧ width v≤k ∧ v.length≤d

def Top (k d : Nat) (v : Word) :=
  Mixed v ∧ width v=min k d ∧ v.length≤d ∧ (k<d → ¬Uniform v)

theorem expand (m : Mixed w) (p : width w≤n) (l : n≤w.length) :
    ∃ u, width u=n ∧ u.length=w.length ∧ Matches u w := by
  induction p with
  | refl => exact ⟨w,rfl,rfl,reflexive m⟩
  | @step a _ ih =>
    obtain ⟨v,s,t,b⟩ := ih (by omega)
    obtain ⟨z,e,g,r⟩ := splitOne (by omega : width v<v.length) (hasMixed b)
    exact ⟨z,by omega,g.trans t,HistoryIso.trans m r b⟩

theorem normal (p : width w=w.length) : Uniform w := by
  have e := (MaxKey.dedupSub w).eq_of_length p
  intro i
  rw [e]

theorem unitCount (p : w.Nodup) (b : i∈w) : w.count i=1 := by
  have a := List.count_eq_zero_of_not_mem (p.not_mem_erase (a:=i))
  rw [List.count_erase_self] at a
  have := List.count_pos_iff.mpr b
  omega

theorem special (t : 2≤k) (l : k<d) : Top k d (HistoryRawCap.twice k) := by
  have h := HistoryRawCap.size (n:=k) (by omega)
  have s : Mixed (HistoryRawCap.twice k) := mixedLaw.mp (Nat.le_trans t (Nat.le_of_eq h.2.symm))
  refine ⟨s,by omega,by omega,?_⟩
  intro _ r
  have a : (HistoryRawCap.twice k).count 1=1 := by
    rw [HistoryRawCap.twice,List.count_cons_of_ne (by decide : 0≠1)]
    exact unitCount List.nodup_range (List.mem_range.mpr (by omega))
  have b := oneCount a r (show 0<width (HistoryRawCap.twice k) by omega)
  change (HistoryRawCap.twice k).length≤width (HistoryRawCap.twice k) at b
  omega

#print axioms expand
#print axioms normal
#print axioms special
end HistoryKCost
end Envelope
