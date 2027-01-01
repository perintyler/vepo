import WideMap
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

theorem supportLe (t : Matches u w) : width w≤width u := by
  obtain ⟨v,s,m,f,r⟩ := t
  have h : w.eraseDups⊆u.eraseDups.map f := by
    intro i p
    obtain ⟨j,b,e⟩ := List.mem_map.mp (onto m r (List.mem_eraseDups.mp p))
    exact List.mem_map.mpr ⟨j,List.mem_eraseDups.mpr (subset s b),e⟩
  have := (Arms.distinct w).length_le_of_subset h
  rwa [List.length_map] at this

theorem widthLe (w : Word) : width w≤w.length := (MaxKey.dedupSub _).length_le

theorem nodupWidth (t : w.Nodup) : width w=w.length :=
  Nat.le_antisymm (widthLe w)
    (t.length_le_of_subset (fun _ m => List.mem_eraseDups.mpr m))

theorem rangeWidth (d : Nat) : width (List.range d)=d := by
  rw [nodupWidth List.nodup_range,List.length_range]

theorem witness (h : Implies Q P) (p : P w) (m : Mixed w) : Wide Q (width w) := by
  obtain ⟨v,t,r⟩ := rawLaw.mp (unitLaw.mp h) _ p m
  exact ⟨_,t,supportLe r⟩

theorem low (s : Short P d) (h : d<2) : Implies Q P := by
  apply unitLaw.mpr
  apply rawLaw.mpr
  intro w p m
  obtain ⟨v,t,l,r⟩ := s _ p m
  have a : w⊆v := support (fun i => (r i).symm) t
  obtain ⟨x,b,y,c,z⟩ := m
  have := HistoryShape.two (w:=v) ⟨x,a b,y,a c,z⟩
  omega

theorem byRange (t : 2≤d) : Mixed (List.range d) := mix List.nodup_range (by simpa)

theorem tight (s : Short P d) (p : P (List.range d)) :
    Implies Q P ↔ (2≤d → Wide Q d) := by
  constructor
  · intro r t
    simpa only [rangeWidth] using witness r p (byRange t)
  intro r
  by_cases h : 2≤d
  · exact HistoryWidth.sufficient (r h) s
  exact low s (by omega)

#print axioms supportLe
#print axioms witness
#print axioms tight
end HistoryWidth
end Envelope
