import FinitePair
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

def width (w : Word) := w.eraseDups.length

def Wide (Q : Policy) (d : Nat) := ∃ w, Q w ∧ d≤width w

def Small (d : Nat) (w : Word) := ∃ v : Word, 0<v.length ∧ v.length≤d ∧ Ratio v w

def Words (d : Nat) (w : Word) := w.length≤d

theorem decodeRange (w : Word) : (List.range w.length).map (decode w)=w := by
  apply List.ext_getElem (by simp)
  intro i p q
  rw [List.getElem_map,List.getElem_range,decode,List.getElem?_eq_getElem q]
  rfl

theorem labels (h : d≤width u) :
    List.range d ⊆ u.map (fun x => u.eraseDups.idxOf x) := by
  intro x p
  have l : x<u.eraseDups.length := Nat.lt_of_lt_of_le (List.mem_range.mp p) h
  exact List.mem_map.mpr ⟨_,List.mem_eraseDups.mp (List.getElem_mem l),
    (Arms.distinct u).idxOf_getElem x l⟩

theorem generate (m : Mixed w) (p : 0<v.length) (l : v.length≤width u)
    (r : Ratio v w) : Matches u w := by
  obtain ⟨z,s,t⟩ := select (labels l) List.nodup_range
  have e := t.map (decode v)
  rw [decodeRange,List.map_map] at e
  have h := (support (u:=w) (v:=v) (fun i => (r i).symm) p).trans e.symm.subset
  refine ⟨z,s,sourceMixed h m,decode v ∘ (fun x => u.eraseDups.idxOf x),?_⟩
  intro i
  rw [e.count_eq,e.length_eq]
  exact r i

theorem sufficient (h : Wide Q d) (s : Short P d) : Implies Q P := by
  obtain ⟨u,a,b⟩ := h
  apply unitLaw.mpr
  apply rawLaw.mpr
  intro w p m
  obtain ⟨v,t,l,r⟩ := s _ p m
  exact ⟨u,a,generate m t (Nat.le_trans l b) r⟩

#print axioms labels
#print axioms generate
#print axioms sufficient
end HistoryWidth
end Envelope
