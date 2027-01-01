import RawCapLift
namespace Envelope
namespace HistoryRawCap
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def Source (k n : Nat) (w : Word) := width w≤k ∧ w.length=n+1

theorem passes (l : w.length=n+1) : Checks k (Source k n) (One w) := by
  rintro _ rfl f m a
  exact ⟨_,⟨a,by simpa using l⟩,reflexive m⟩

theorem noMatch (a : k<n) (b : 2≤n) (p : Source k n u)
    (l : w.length=n) (c : w.count i=1) : ¬Matches u w := by
  rintro ⟨v,h,m,f,r⟩
  have d : n∣v.length := by
    have z := r i
    rw [c,Nat.mul_one,l,List.length_map] at z
    exact ⟨_,z.symm⟩
  rcases h with rfl|⟨g,rfl⟩
  · rw [p.2] at d
    have t := Nat.dvd_sub d (Nat.dvd_refl n)
    have := Nat.le_of_dvd (by omega) t
    omega
  have t : (u.eraseDups.filter g).length≤k := Nat.le_trans (List.length_filter_le _ _) p.1
  have := Nat.le_of_dvd (positive m) d
  omega

theorem image (b : 2≤n) (l : n≤width w) :
    ∃ v, Face w v ∧ Mixed v ∧ ∃ f : Nat → Nat,
      Mixed (v.map f) ∧ width (v.map f)≤2 ∧ (v.map f).length=n ∧ (v.map f).count 1=1 := by
  obtain ⟨v,s,t⟩ := HistoryAtom.select (labels l) List.nodup_range
  let z := skew (n-2)
  have e : z.length=n := by simp [z,skew];omega
  have p := t.map (decode z)
  rw [List.map_map,show (List.range n).map (decode z)=z by
    simpa only [e] using decodeRange z] at p
  have m : Mixed z := skewMixed _
  have a := sourceMixed p.symm.subset m
  obtain ⟨x,g,y,h,d⟩ := m
  refine ⟨v,s,a,decode z ∘ (fun i => w.eraseDups.idxOf i),
    ⟨x,p.symm.subset g,y,p.symm.subset h,d⟩,?_,p.length_eq.trans e,?_⟩
  · apply overCap (I:=members z)
    · exact capLaw.mpr (skewLe ⟨_,rfl⟩)
    exact fun _ h => p.subset h
  rw [p.count_eq]
  simp [z,skew,List.count_replicate]

#print axioms passes
#print axioms noMatch
#print axioms image
end HistoryRawCap
end Envelope
