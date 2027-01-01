import RawCapMiss
namespace Envelope
namespace HistoryRawCap
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

theorem failed (a : k<n) (b : 2≤n) (s : n≤width w) :
    ¬Within 2 (Source k n) (One w) := by
  obtain ⟨v,t,m,f,r,l,e,c⟩ := image b s
  intro h
  obtain ⟨u,p,q⟩ := exactLaw.mp h _ ⟨r,l,v,⟨m,w,rfl,t⟩,f,rfl⟩
  exact noMatch a b p e c q

theorem sharp (a : 2≤k) (b : k<n) (l : w.length=n+1) (s : n≤width w) :
    Checks k (Source k n) (One w) ∧
      (∀ d, Within d (Source k n) (One w) ↔ d<2) := by
  refine ⟨passes l,fun d => ⟨?_,noPair⟩⟩
  intro h
  apply Nat.lt_of_not_ge
  intro t
  apply failed b (Nat.le_trans a (Nat.le_of_lt b)) s
  rw [bySize] at h ⊢
  exact fun v p => Nat.lt_of_le_of_lt t (h _ p)

def twice (n : Nat) := 0::List.range n

theorem size (a : 0<n) : (twice n).length=n+1 ∧ width (twice n)=n := by
  have s : List.range n⊆(twice n).eraseDups :=
    fun _ p => List.mem_eraseDups.mpr (List.mem_cons_of_mem 0 p)
  have u : (twice n).eraseDups⊆List.range n := by
    intro i h
    rcases List.mem_cons.mp (List.mem_eraseDups.mp h) with rfl|p
    · exact List.mem_range.mpr a
    exact p
  refine ⟨by simp [twice],Nat.le_antisymm ?_ ?_⟩
  · simpa [width] using (Arms.distinct _).length_le_of_subset u
  simpa [width] using List.nodup_range.length_le_of_subset s

#print axioms failed
#print axioms sharp
#print axioms size
end HistoryRawCap
end Envelope
